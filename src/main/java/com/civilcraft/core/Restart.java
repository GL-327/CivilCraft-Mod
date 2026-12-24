package com.civilcraft.core;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.text.Txt;
import com.mojang.brigadier.CommandDispatcher;
import net.minecraft.commands.arguments.IntegerArgument;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.storage.LevelResource;

/**
 * {@code /cca restart [minutes]}: a countdown in chat, a save, a polite kick and a stop. Whatever starts the server again does the rest.
 * The next start leaves a welcome back line for everyone who joins in the first half hour.
 */
public final class Restart {
	private static final int[] CHECKPOINTS = {600, 300, 60, 30, 10};
	private static final long WELCOME_MILLIS = 30L * 60 * 1000;
	private static final Set<UUID> WELCOMED = new HashSet<>();
	private static Tasks.Handle countdown;
	private static long markerMillis;

	private Restart() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> register(dispatcher));
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			WELCOMED.clear();
			markerMillis = readMarker(server);
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> countdown = null);
		Tasks.mustEnd(Restart::running);
		ServerPlayerEvents.JOIN.register(player -> {
			if (markerMillis > 0 && System.currentTimeMillis() - markerMillis < WELCOME_MILLIS && WELCOMED.add(player.getUUID())) {
				Txt.send(player, "&7Welcome back. The server was restarted so that an update could go in.");
			}
		});
	}

	/** The seconds left at which the countdown speaks, for a countdown of this many seconds in total, longest first. */
	public static List<Integer> checkpoints(int totalSeconds) {
		List<Integer> out = new ArrayList<>();
		for (int seconds : CHECKPOINTS) {
			if (seconds < totalSeconds) {
				out.add(seconds);
			}
		}
		return out;
	}

	public static String words(int seconds) {
		if (seconds >= 60 && seconds % 60 == 0) {
			int minutes = seconds / 60;
			return minutes + (minutes == 1 ? " minute" : " minutes");
		}
		return seconds + " seconds";
	}

	public static boolean running() {
		return countdown != null;
	}

	/** Starts the countdown. False if one is already running. */
	public static boolean start(MinecraftServer server, int minutes) {
		if (countdown != null) {
			return false;
		}
		if (server.getPlayerList().getPlayers().isEmpty()) {
			// An empty server stops ticking after a minute, so a countdown would never end and nobody is there to hear it.
			finish(server);
			return true;
		}
		int total = Math.max(1, minutes) * 60;
		long end = Tasks.tick() + total * 20L;
		Txt.broadcast("&6The server restarts in " + words(total) + " to put an update in. Your progress is saved first. Rejoin from the server list in about a minute.");
		List<Integer> marks = checkpoints(total);
		Set<Integer> told = new HashSet<>();
		told.add(total);
		countdown = Tasks.every(20, () -> {
			long left = (end - Tasks.tick() + 19) / 20;
			for (int mark : marks) {
				if (left <= mark && told.add(mark)) {
					Txt.broadcast("&6Restart in " + words(mark) + ".");
				}
			}
			if (left <= 0) {
				finish(server);
			}
		});
		return true;
	}

	public static boolean cancel() {
		if (countdown == null) {
			return false;
		}
		countdown.cancel();
		countdown = null;
		Txt.broadcast("&aThe restart is called off.");
		return true;
	}

	private static void finish(MinecraftServer server) {
		if (countdown != null) {
			countdown.cancel();
			countdown = null;
		}
		try {
			Files.writeString(marker(server), Long.toString(System.currentTimeMillis()));
		} catch (IOException e) {
			CivilCraft.LOGGER.warn("Could not leave the restart note", e);
		}
		for (ServerPlayer player : new ArrayList<>(server.getPlayerList().getPlayers())) {
			player.connection.disconnect(Component.literal("The server is restarting for an update. Rejoin from the server list in about a minute."));
		}
		server.halt(false);
	}

	private static Path marker(MinecraftServer server) {
		return server.getWorldPath(LevelResource.ROOT).resolve("civilcraft").resolve("restart.marker");
	}

	private static long readMarker(MinecraftServer server) {
		Path file = marker(server);
		try {
			if (Files.exists(file)) {
				long when = Long.parseLong(Files.readString(file).trim());
				Files.delete(file);
				return when;
			}
		} catch (IOException | NumberFormatException e) {
			CivilCraft.LOGGER.warn("Could not read the restart note", e);
		}
		return 0;
	}

	private static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
		dispatcher.register(Commands.literal("cca").then(Commands.literal("restart").requires(Perms.admin())
			.executes(context -> run(context.getSource(), 5))
			.then(Commands.literal("cancel").executes(context -> {
				context.getSource().sendSystemMessage(Component.literal(cancel() ? "Called off." : "No restart is counting down."));
				return 1;
			}))
			.then(Commands.argument("minutes", IntegerArgument.integer(1, 60)).executes(context -> run(context.getSource(), IntegerArgument.getInteger(context, "minutes"))))));
	}

	private static int run(CommandSourceStack source, int minutes) {
		boolean started = start(source.getServer(), minutes);
		source.sendSystemMessage(Component.literal(started ? "Restart in " + words(minutes * 60) + ". /cca restart cancel calls it off." : "A restart is already counting down."));
		return started ? 1 : 0;
	}
}

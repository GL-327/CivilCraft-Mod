package com.civilcraft.core;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.text.Txt;
import com.mojang.brigadier.CommandDispatcher;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

/**
 * Pauses a part of the mod when its scheduled tasks keep failing, so one broken feature cannot flood the log or stop the others.
 * A part is the first two package names under {@code com.civilcraft}, read from the class of the task. Ten failures inside a
 * minute trip it: its repeating tasks stop running until an admin resets it or the server restarts, and the opped players are told once.
 */
public final class Breaker {
	public static final int LIMIT = 10;
	public static final int WINDOW_TICKS = 1200;

	/** What the scheduler should do about one failure. */
	public enum Verdict {
		/** The first failure of this part since the server started: log it in full. */
		FIRST,
		/** A later failure: one short line is enough. */
		AGAIN,
		/** This failure was the tenth: log it in full and tell the admins. */
		TRIPPED
	}

	private static final Map<String, ArrayDeque<Long>> FAILURES = new HashMap<>();
	private static final Set<String> SEEN = new HashSet<>();
	private static final Set<String> TRIPPED = new TreeSet<>();

	private Breaker() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> register(dispatcher));
	}

	/** The part of the mod a task belongs to, such as {@code world.copies} or {@code skills}. */
	public static String systemOf(Class<?> type) {
		String name = type.getName();
		String prefix = "com.civilcraft.";
		if (!name.startsWith(prefix)) {
			return "other";
		}
		StringBuilder part = new StringBuilder();
		int taken = 0;
		for (String piece : name.substring(prefix.length()).split("\\.")) {
			if (taken == 2 || piece.isEmpty() || !Character.isLowerCase(piece.charAt(0))) {
				break;
			}
			part.append(taken++ == 0 ? "" : ".").append(piece);
		}
		return part.isEmpty() ? "mod" : part.toString();
	}

	public static Verdict failed(String system, long tick) {
		ArrayDeque<Long> times = FAILURES.computeIfAbsent(system, key -> new ArrayDeque<>());
		while (!times.isEmpty() && times.peekFirst() <= tick - WINDOW_TICKS) {
			times.pollFirst();
		}
		times.addLast(tick);
		boolean first = SEEN.add(system);
		if (Config.get().circuitBreaker && times.size() >= LIMIT && TRIPPED.add(system)) {
			return Verdict.TRIPPED;
		}
		return first ? Verdict.FIRST : Verdict.AGAIN;
	}

	public static boolean isTripped(String system) {
		return !TRIPPED.isEmpty() && TRIPPED.contains(system);
	}

	public static List<String> tripped() {
		return List.copyOf(TRIPPED);
	}

	public static boolean reset(String system) {
		FAILURES.remove(system);
		return TRIPPED.remove(system);
	}

	static void clear() {
		FAILURES.clear();
		SEEN.clear();
		TRIPPED.clear();
	}

	/** Tells every opped player, once, that a part has been paused. */
	static void announce(String system) {
		try {
			String text = "&cThe " + system + " part of the mod failed " + LIMIT + " times in a minute and is paused. Its repeating tasks have stopped. "
				+ "&7/cca breaker reset " + system + " &cstarts it again.";
			for (ServerPlayer player : Tasks.server().getPlayerList().getPlayers()) {
				if (Perms.isAdmin(player)) {
					Txt.send(player, text);
				}
			}
		} catch (RuntimeException e) {
			CivilCraft.LOGGER.warn("Could not tell the admins that {} is paused", system, e);
		}
	}

	private static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
		dispatcher.register(Commands.literal("cca").then(Commands.literal("breaker").requires(Perms.admin())
			.executes(context -> {
				List<String> list = tripped();
				context.getSource().sendSystemMessage(Component.literal(list.isEmpty() ? "Nothing is paused." : "Paused: " + String.join(", ", list)));
				return list.size();
			})
			.then(Commands.literal("selftest").executes(context -> {
				com.civilcraft.core.selftest.BreakerSelfTest.start();
				context.getSource().sendSystemMessage(Component.literal("A task that fails on purpose is running. In about three seconds "
					+ com.civilcraft.core.selftest.BreakerSelfTest.PART + " should be paused. /cca breaker reset " + com.civilcraft.core.selftest.BreakerSelfTest.PART + " ends the test."));
				return 1;
			}))
			.then(Commands.literal("reset").then(Commands.argument("part", StringArgument.word())
				.suggests(SuggestionProviders.serverOnly((server, context, builder) -> SuggestionContext.suggest(tripped(), builder)))
				.executes(context -> {
					String part = StringArgument.getString(context, "part");
					boolean was = reset(part);
					context.getSource().sendSystemMessage(Component.literal(was ? part + " is running again." : part + " was not paused."));
					return was ? 1 : 0;
				})))));
	}
}

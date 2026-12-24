package com.civilcraft.core;

import com.civilcraft.CivilCraft;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.CommandDispatcher;
import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;

/**
 * {@code /cca pack}: builds the Java resource pack again with Polymer and says what a host that serves it has to change.
 * A host that hands out the pack serves the file from its own address, so this only makes the file and reads off its numbers.
 */
public final class PackRefresh {
	private PackRefresh() {
	}

	static void init() {
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> register(dispatcher));
	}

	static Path pack() {
		return FabricLoader.getInstance().getGameDir().resolve("polymer").resolve("resource_pack.zip");
	}

	/** The SHA-1 of a file, in lower case hex. */
	public static String sha1(Path file) throws IOException {
		try (InputStream in = Files.newInputStream(file)) {
			MessageDigest digest = MessageDigest.getInstance("SHA-1");
			byte[] buffer = new byte[1 << 16];
			for (int read = in.read(buffer); read >= 0; read = in.read(buffer)) {
				digest.update(buffer, 0, read);
			}
			return HexFormat.of().formatHex(digest.digest());
		} catch (NoSuchAlgorithmException e) {
			throw new IllegalStateException(e);
		}
	}

	/** The id Polymer gives the pack, which the host must use as {@code resource-pack-id}. */
	static String packId() {
		Path file = FabricLoader.getInstance().getConfigDir().resolve("polymer").resolve("resource-pack.json");
		try {
			JsonObject json = JsonParser.parseString(Files.readString(file)).getAsJsonObject();
			return json.has("main_uuid") ? json.get("main_uuid").getAsString() : "unknown";
		} catch (IOException | RuntimeException e) {
			return "unknown";
		}
	}

	static String describe(Path file, String id) throws IOException {
		return "Pack built: " + String.format("%.1f", Files.size(file) / 1_048_576.0) + " MB. A host that serves it needs resource-pack-sha1="
			+ sha1(file) + " and resource-pack-id=" + id + ". The pack for Bedrock players has to be made again as well, and the proxy restarted.";
	}

	private static void register(CommandDispatcher<CommandSourceStack> dispatcher) {
		dispatcher.register(Commands.literal("cca").then(Commands.literal("pack").requires(Perms.admin()).executes(context -> {
			CommandSourceStack source = context.getSource();
			MinecraftServer server = source.getServer();
			server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), "polymer generate-pack");
			source.sendSystemMessage(Component.literal("Building the pack. The numbers follow in a few seconds."));
			Tasks.later(160, () -> {
				try {
					source.sendSystemMessage(Component.literal(describe(pack(), packId())));
				} catch (IOException e) {
					CivilCraft.LOGGER.warn("Could not read the built pack", e);
					source.sendSystemMessage(Component.literal("The pack file could not be read. See the log."));
				}
			});
			return 1;
		})));
	}
}

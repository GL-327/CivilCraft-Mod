package com.civilcraft.core;

import com.civilcraft.CivilCraft;
import com.civilcraft.bedrock.Platform;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import eu.pb4.polymer.autohost.api.AutoHostUtils;
import eu.pb4.polymer.autohost.api.ResourcePackDataProvider;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Optional;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.context.PacketContext;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.network.protocol.common.ClientboundResourcePackPopPacket;
import net.minecraft.network.protocol.common.ClientboundResourcePackPushPacket;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer.ServerResourcePackInfo;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/**
 * The game's own tools, food and other things with a shape of their own in the hand. It replaces no picture of the game. It is a pack apart
 * from the one the mod needs, so anybody can leave it out in {@code /cc settings} and see the game as they know it.
 */
public final class FreshLook {
	private static final Identifier ID = Ids.of("fresh_look");
	private static final String ZIP = "civilcraft-look.zip";
	/** The pack is known to a client by this, so it can be taken away again without touching the other one. */
	private static final UUID PACK = UUID.nameUUIDFromBytes("civilcraft:fresh_look".getBytes(StandardCharsets.UTF_8));

	public static final class Choice {
		public boolean off;
	}

	private static final ProfileKey<Choice> KEY = ProfileKey.of("fresh_look", Choice.class, Choice::new);
	private static boolean hosted;
	private static String sha1 = "";

	private FreshLook() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTING.register(server -> host());
		// Where Polymer hands out the mod's own pack this one goes with it, so a player waits once and not twice.
		AutoHostUtils.SEND_RESOURCE_PACK_COLLECTOR.register((provider, context, packs) -> {
			var profile = context.get(PacketContext.GAME_PROFILE);
			if (hosted && Config.get().freshLook && profile != null && !Profiles.of(profile.id()).get(KEY).off) {
				packs.accept(provider.createProperties(context, PACK, ID, sha1));
			}
		});
		// Where the packs come from a web address of the server's own, this one follows once the player is in.
		ServerPlayerEvents.JOIN.register(player -> {
			if (elsewhere() && wears(player)) {
				put(player);
			}
		});
	}

	/** Whether this server has the look to give and the player's game can show it. */
	public static boolean offered(ServerPlayer player) {
		return Config.get().freshLook && (hosted || elsewhere()) && !Platform.isBedrock(player);
	}

	public static boolean wears(ServerPlayer player) {
		return offered(player) && !Profiles.of(player).get(KEY).off;
	}

	/** Puts it on or takes it off, there and then. Returns whether they wear it now. */
	public static boolean toggle(ServerPlayer player) {
		Choice choice = Profiles.of(player).get(KEY);
		choice.off = !choice.off;
		Profiles.of(player).markDirty();
		if (choice.off) {
			player.connection.send(new ClientboundResourcePackPopPacket(Optional.of(PACK)));
		} else {
			put(player);
		}
		return !choice.off;
	}

	private static void put(ServerPlayer player) {
		ServerResourcePackInfo pack = pack(player);
		if (pack != null) {
			player.connection.send(new ClientboundResourcePackPushPacket(pack.id(), pack.url(), pack.hash(), false, Optional.empty()));
		}
	}

	private static @Nullable ServerResourcePackInfo pack(ServerPlayer player) {
		if (elsewhere()) {
			return new ServerResourcePackInfo(PACK, Config.get().freshLookUrl, Config.get().freshLookSha1, false, null);
		}
		return hosted ? ResourcePackDataProvider.getActive().createProperties(player.connection.getPacketContext(), PACK, ID, sha1) : null;
	}

	private static boolean elsewhere() {
		return !Config.get().freshLookUrl.isBlank();
	}

	/** The jar carries the pack. Polymer hosts files, so it is written out beside the main one. */
	private static void host() {
		hosted = false;
		try (InputStream zip = FreshLook.class.getResourceAsStream("/" + ZIP)) {
			if (zip == null) {
				CivilCraft.LOGGER.warn("{} is not in this build, so nobody is offered the fresh look", ZIP);
				return;
			}
			Path file = FabricLoader.getInstance().getGameDir().resolve("polymer").resolve(ZIP);
			Files.createDirectories(file.getParent());
			Files.copy(zip, file, StandardCopyOption.REPLACE_EXISTING);
			AutoHostUtils.registerHostedFile(ID, file);
			sha1 = HexFormat.of().formatHex(MessageDigest.getInstance("SHA-1").digest(Files.readAllBytes(file)));
			hosted = true;
		} catch (IOException | NoSuchAlgorithmException e) {
			CivilCraft.LOGGER.warn("Could not write out the fresh look", e);
		}
	}
}

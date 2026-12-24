package com.civilcraft.mobs.boss.file;

import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.stats.damage.Damage;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import java.util.LinkedHashSet;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.Commands;
import net.minecraft.server.level.ServerPlayer;

/** {@code /boss}: the files of the bosses a player has met, read again, and the switch for bosses they have beaten. */
public final class BossFileCommand {
	private BossFileCommand() {
	}

	public static void init() {
		BossFight.ENDED.register(BossFileCommand::ended);
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("boss")
			.executes(ctx -> list(ctx.getSource().getPlayerOrException()))
			.then(Commands.literal("skip").executes(ctx -> toggle(ctx.getSource().getPlayerOrException())))
			.then(Commands.argument("boss", StringArgument.greedyString()).suggests(SuggestionProviders.serverOnly((server, typing, builder) -> {
				ServerPlayer player = typing.getSource().entity() instanceof ServerPlayer who ? who : null;
				java.util.List<String> ids = new java.util.ArrayList<>();
				if (player != null) {
					BossPrefs.seenIds(player).forEach(ids::add);
				}
				return SuggestionContext.suggest(ids, builder);
			})).executes(ctx -> read(ctx.getSource().getPlayerOrException(), StringArgument.getString(ctx, "boss"))))));
	}

	private static void ended(BossFight fight, boolean defeated) {
		if (!defeated) {
			return;
		}
		String id = fight.fileId();
		Set<UUID> who = new LinkedHashSet<>(Damage.shares(fight.boss()).keySet());
		for (ServerPlayer player : fight.present()) {
			who.add(player.getUUID());
		}
		for (UUID uuid : who) {
			ServerPlayer player = fight.level().getServer().getPlayerList().getPlayer(uuid);
			if (player != null) {
				BossPrefs.beaten(player, id);
			}
		}
	}

	private static int list(ServerPlayer player) {
		Set<String> seen = BossPrefs.seenIds(player);
		if (seen.isEmpty()) {
			Txt.send(player, "&7The chip has not read you a boss file yet. One is read out when a boss wakes.");
			return 1;
		}
		StringBuilder names = new StringBuilder();
		for (String id : seen) {
			BossFile file = BossFiles.get(id);
			if (file != null) {
				names.append(names.isEmpty() ? "" : "&7, ").append("&f").append(file.folk());
			}
		}
		Txt.send(player, "&7Files you have heard: " + names + "&7. Use &f/boss <name or id>&7 to read one again.");
		Txt.send(player, "&7Skipping the reading for bosses you have beaten is &f" + (BossPrefs.of(player).skipBeaten ? "on" : "off") + "&7 (/boss skip).");
		return 1;
	}

	private static int toggle(ServerPlayer player) {
		BossPrefs.Data data = BossPrefs.of(player);
		data.skipBeaten = !data.skipBeaten;
		BossPrefs.save(player);
		Txt.send(player, data.skipBeaten ? "&aBosses you have beaten are not read out to you." : "&7Every boss is read out to you again.");
		return 1;
	}

	private static int read(ServerPlayer player, String query) {
		BossFile file = find(player, query);
		if (file == null) {
			Txt.send(player, "&cThe chip has no file under that name for you.");
			return 0;
		}
		Briefing.send(player, file);
		return 1;
	}

	/** A file the player has been shown, found by id or by folk name. */
	static @org.jspecify.annotations.Nullable BossFile find(ServerPlayer player, String query) {
		String wanted = query.trim().toLowerCase(java.util.Locale.ROOT);
		for (String id : BossPrefs.seenIds(player)) {
			BossFile file = BossFiles.get(id);
			if (file != null && (id.equals(wanted) || file.folk().toLowerCase(java.util.Locale.ROOT).equals(wanted))) {
				return file;
			}
		}
		return null;
	}
}

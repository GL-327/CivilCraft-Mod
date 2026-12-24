package com.civilcraft.bedrock;

import com.civilcraft.core.Perms;
import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.hud.Sidebar;
import com.civilcraft.core.player.ProfileKey;
import com.civilcraft.core.player.Profiles;
import com.civilcraft.core.text.Txt;
import com.civilcraft.minimap.Waypoints;
import com.civilcraft.faction.Factions;
import com.civilcraft.world.copies.Gates;
import com.civilcraft.world.travel.FastTravel;
import net.minecraft.commands.arguments.StringArgument;
import net.minecraft.commands.suggestions.SuggestionContext;
import net.minecraft.commands.suggestions.SuggestionProviders;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.commands.Commands;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import org.jspecify.annotations.Nullable;

/**
 * Makes up for what Bedrock cannot show or do. The minimap is drawn with a custom font in boss bar titles, which Bedrock does
 * not draw, so a Bedrock player gets a text compass in the sidebar instead. Name plates reach further and aim is helped (see
 * {@link Aim}). Everything here is for Bedrock players only and each part has a switch.
 */
public final class Bedrock {
	public static class Prefs {
		public boolean aim = true;
		public boolean compass = true;
	}

	private static final ProfileKey<Prefs> PREFS = ProfileKey.of("bedrock", Prefs.class, Prefs::new);
	private static final int MAX_LINES = 5;
	private static final int ORDER = 15;

	private record Cached(long tick, List<Pointers.Reading> readings) {
	}

	private static final Map<UUID, Cached> CACHE = new HashMap<>();

	private Bedrock() {
	}

	public static void init() {
		Aim.init();
		for (int line = 0; line < MAX_LINES; line++) {
			int index = line;
			Sidebar.addDetail(ORDER, player -> compass(player, index));
		}
		ServerPlayerEvents.LEAVE.register(player -> CACHE.remove(player.getUUID()));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> CACHE.clear());
		CommandRegistrationCallback.EVENT.register((dispatcher, context, selection) -> dispatcher.register(Commands.literal("bedrock")
			.executes(ctx -> status(ctx.getSource().getPlayerOrException()))
			.then(Commands.literal("aim").executes(ctx -> toggleAim(ctx.getSource().getPlayerOrException())))
			.then(Commands.literal("compass").executes(ctx -> toggleCompass(ctx.getSource().getPlayerOrException())))
			.then(Commands.literal("platform").requires(Perms.admin()).then(Commands.argument("player", EntityArgument.player())
				.executes(ctx -> platform(ctx.getSource(), EntityArgument.getPlayer(ctx, "player"), null))
				.then(Commands.argument("as", StringArgument.word()).suggests(SuggestionProviders.serverOnly((server, typing, builder) -> SuggestionContext.suggest(java.util.List.of(Platform.BEDROCK, Platform.JAVA, Platform.AUTO), builder))).executes(ctx -> platform(ctx.getSource(), EntityArgument.getPlayer(ctx, "player"), StringArgument.getString(ctx, "as"))))))));
	}

	static Prefs prefs(ServerPlayer player) {
		return Profiles.of(player).get(PREFS);
	}

	private static int status(ServerPlayer player) {
		if (!Platform.isBedrock(player)) {
			Txt.send(player, "&7You are on Java. These helps are for Bedrock players.");
			return 1;
		}
		Prefs prefs = prefs(player);
		Txt.send(player, "&aBedrock. &7Aim help is &f" + (prefs.aim ? "on" : "off") + "&7 (/bedrock aim). The compass in the sidebar is &f"
			+ (prefs.compass ? "on" : "off") + "&7 (/bedrock compass).");
		return 1;
	}

	private static int toggleAim(ServerPlayer player) {
		Prefs prefs = prefs(player);
		prefs.aim = !prefs.aim;
		Profiles.of(player).markDirty();
		Txt.send(player, prefs.aim ? "&aAim help on. &7A swing that just misses lands on a hostile mob and arrows bend a little toward one."
			: "&7Aim help off.");
		return 1;
	}

	private static int toggleCompass(ServerPlayer player) {
		Prefs prefs = prefs(player);
		prefs.compass = !prefs.compass;
		Profiles.of(player).markDirty();
		Sidebar.touch(player);
		Txt.send(player, prefs.compass ? "&aCompass on. &7The nearest places show in the sidebar." : "&7Compass off.");
		return 1;
	}

	private static int platform(net.minecraft.commands.CommandSourceStack source, ServerPlayer target, @Nullable String as) {
		String name = target.getGameProfile().name();
		if (as == null) {
			String forced = Platform.forced(target);
			source.sendSuccess(() -> Txt.of("&7" + name + " is on &f" + (Platform.isBedrock(target) ? "Bedrock" : "Java") + "&7. Client brand &f"
				+ Platform.brand(target) + "&7, set by hand: &f" + (forced == null ? "no" : forced) + "&7."), false);
			return 1;
		}
		if (!as.equals(Platform.BEDROCK) && !as.equals(Platform.JAVA) && !as.equals(Platform.AUTO)) {
			source.sendFailure(Txt.of("&cSay bedrock, java or auto."));
			return 0;
		}
		Platform.force(target, as);
		source.sendSuccess(() -> Txt.of("&a" + name + " is now " + (as.equals(Platform.AUTO) ? "told apart by the client brand" : "set to " + as) + "."), true);
		return 1;
	}

	/** What the compass points at: teammates, waystones, tunnels and the waypoints the player is shown, in the world they stand in. */
	static List<Pointers.Spot> spots(ServerPlayer player) {
		List<Pointers.Spot> out = new ArrayList<>();
		for (ServerPlayer mate : Factions.located(player)) {
			if (mate.level() == player.level()) {
				out.add(new Pointers.Spot("&a", mate.getGameProfile().name(), mate.getX(), mate.getZ()));
			}
		}
		String dimension = player.level().dimension().identifier().toString();
		for (FastTravel.Waystone stone : FastTravel.allWaystones()) {
			if (dimension.equals(stone.dimension)) {
				out.add(new Pointers.Spot("&b", stone.name, stone.x, stone.z));
			}
		}
		for (Gates.Pin tunnel : Gates.pins(player)) {
			out.add(new Pointers.Spot(tunnel.repaired() ? "&d" : "&8", tunnel.repaired() ? "Tunnel" : "Broken tunnel", tunnel.x(), tunnel.z()));
		}
		for (Waypoints.Mark mark : Waypoints.shown(player)) {
			out.add(new Pointers.Spot("&e", mark.name, mark.x, mark.z));
		}
		return out;
	}

	private static @Nullable Component compass(ServerPlayer player, int index) {
		Config config = Config.get();
		if (index >= config.bedrockCompassLines || !Platform.assisted(player) || !prefs(player).compass) {
			return null;
		}
		long now = Tasks.tick();
		Cached cached = CACHE.get(player.getUUID());
		if (cached == null || cached.tick != now) {
			cached = new Cached(now, Pointers.nearest(spots(player), player.getX(), player.getZ(), config.bedrockCompassLines, config.bedrockCompassRange));
			CACHE.put(player.getUUID(), cached);
		}
		return index < cached.readings.size() ? Txt.of(cached.readings.get(index).text()) : null;
	}
}

package com.civilcraft.world.copies;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.Ability;
import com.civilcraft.items.CustomItem;
import com.civilcraft.items.ItemKind;
import com.civilcraft.items.ItemTags;
import com.civilcraft.items.Look;
import com.civilcraft.items.Rarity;
import com.civilcraft.items.Recipe;
import com.civilcraft.items.Source;
import com.civilcraft.items.Station;
import com.civilcraft.items.Trigger;
import com.civilcraft.items.content.Costs;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/** The Copy Transit Device: a way home from inside a copy, with no tunnel and no ore. It goes nowhere else. */
public final class Transit {
	public static final String ID = "tunnel_device";
	private static final int TICK = 5;

	/** A trip home being warmed up. */
	private record Pending(long started) {
	}

	private static final Map<UUID, Pending> PENDING = new HashMap<>();
	private static final Map<UUID, Long> HURT = new HashMap<>();
	private static final Map<UUID, Long> TRIPS = new HashMap<>();

	private Transit() {
	}

	static void init() {
		ServerLivingEntityEvents.AFTER_DAMAGE.register((entity, source, base, taken, blocked) -> {
			if (entity instanceof ServerPlayer player && taken > 0) {
				HURT.put(player.getUUID(), Tasks.tick());
			}
		});
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(TICK, Transit::tick));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			PENDING.clear();
			HURT.clear();
			TRIPS.clear();
		});
		ServerPlayConnectionEvents.DISCONNECT.register((handler, server) -> {
			UUID id = handler.player.getUUID();
			PENDING.remove(id);
			HURT.remove(id);
			TRIPS.remove(id);
		});
	}

	public static void register() {
		ItemTags.file("Copy transit hardware | Hold for collection", ID);
		CustomItem.of(ID, "Copy Transit Device", ItemKind.CONSUMABLE, Rarity.MYTHIC)
			.look(Look.of(Items.RECOVERY_COMPASS).model("copy_transit_device").glint())
			.ability(Ability.of("Transit", Trigger.RIGHT_CLICK,
				"Inside a copy, starts a short warm-up and then takes you home. Taking a hit breaks it.", use -> open(use.player())))
			.lore("&7A tunnel you can carry, one way.", "&7It only knows the way back.")
			.tier(5).stack(1).source(Source.CRAFTED).sell(6_000_000).register();
		Costs.of(Recipe.shapeless(ID, 1), "echo_lattice", 3, "stuck_pixel", 12, "torn_facet", 12, "refined_ender_pearl", 8, "runic_keystone", 1)
			.station(Station.ALTAR).register();
	}

	private static boolean open(ServerPlayer player) {
		if (!Config.get().tunnelDevice) {
			Txt.actionBar(player, "&7The device is dormant.");
			return false;
		}
		if (Copies.of(player.level()) == null) {
			Txt.actionBar(player, "&7The device only works inside a copy.");
			return false;
		}
		request(player);
		return true;
	}

	private static void request(ServerPlayer player) {
		String why = Runs.on(player) ? "A run holds you here. Finish it first." : PENDING.containsKey(player.getUUID()) ? "The device is already warming."
			: Timing.refusal(Tasks.tick(), HURT.getOrDefault(player.getUUID(), Timing.NEVER), TRIPS.getOrDefault(player.getUUID(), Timing.NEVER));
		if (why != null) {
			Txt.actionBar(player, "&c" + why);
			return;
		}
		PENDING.put(player.getUUID(), new Pending(Tasks.tick()));
		Txt.actionBar(player, "&bThe device is warming. Taking a hit stops it.");
	}

	private static void tick() {
		long now = Tasks.tick();
		for (Iterator<Map.Entry<UUID, Pending>> it = PENDING.entrySet().iterator(); it.hasNext(); ) {
			Map.Entry<UUID, Pending> entry = it.next();
			ServerPlayer player = Tasks.server().getPlayerList().getPlayer(entry.getKey());
			Pending pending = entry.getValue();
			if (player == null || !player.isAlive()) {
				it.remove();
			} else if (Timing.interrupted(pending.started, HURT.getOrDefault(entry.getKey(), Timing.NEVER))) {
				it.remove();
				Txt.actionBar(player, "&cThe device went dark. You were hit.");
			} else if (!Timing.warmedUp(now, pending.started)) {
				player.level().sendParticles(ParticleTypes.REVERSE_PORTAL, player.getX(), player.getY() + 1, player.getZ(), 8, 0.4, 0.7, 0.4, 0.05);
				Txt.actionBar(player, "&bThe device is warming &7" + Timing.seconds(Timing.WARMUP_TICKS - (now - pending.started)) + "s");
			} else {
				it.remove();
				TRIPS.put(player.getUUID(), now);
				if (Copies.of(player.level()) != null) {
					Trips.home(player);
				}
			}
		}
	}
}

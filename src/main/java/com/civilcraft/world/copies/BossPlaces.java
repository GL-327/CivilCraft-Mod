package com.civilcraft.world.copies;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.mobs.boss.BossFight;
import com.civilcraft.vfx.Sfx;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Wakes the thing at a copy's way down when somebody walks into its place, and decides what beating it opens. */
public final class BossPlaces {
	private static final long REST_MS = 25 * 60_000L;
	private static final int TICK = 20;
	private static final double WAKES = 17;
	private static final int WARNING_SECONDS = 4;
	/** How far round a called boss everyone counts as being in the fight. */
	private static final double CROWD = 48;
	/** How near somebody has to be before a place is looked over, close enough that its chunks are loaded. */
	private static final double MEND = 96;

	private static final Map<Copy, Integer> COUNTDOWN = new HashMap<>();

	private BossPlaces() {
	}

	static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> Tasks.every(TICK, BossPlaces::tick));
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> COUNTDOWN.clear());
	}

	private static void tick() {
		for (Copy copy : CopyWorlds.loaded()) {
			List<CopySites.Placed> places = CopyWorlds.sites(copy).bossPlaces();
			ServerLevel level = CopyWorlds.level(copy);
			mend(copy, level, places);
			if (places.isEmpty() || !ready(copy)) {
				COUNTDOWN.remove(copy);
				continue;
			}
			// One fight a copy: whichever of its places somebody walks into first wakes it.
			BlockPos floor = null;
			List<ServerPlayer> near = List.of();
			for (CopySites.Placed place : places) {
				near = around(level, Vec3.atBottomCenterOf(place.zone("boss")), WAKES);
				if (!near.isEmpty()) {
					floor = place.zone("boss");
					break;
				}
			}
			if (floor == null) {
				COUNTDOWN.remove(copy);
				continue;
			}
			int left = COUNTDOWN.merge(copy, -1, Integer::sum);
			if (left < 0) {
				left = WARNING_SECONDS;
				COUNTDOWN.put(copy, left);
			}
			if (left > 0) {
				for (ServerPlayer player : near) {
					Txt.actionBar(player, "&cSomething here has noticed you. &f" + left);
					Sfx.playTo(player, SoundEvents.WARDEN_HEARTBEAT, 1f, 0.8f);
				}
				continue;
			}
			COUNTDOWN.remove(copy);
			start(copy, level, Vec3.atBottomCenterOf(floor));
		}
	}

	/** Has each place stand whole once somebody comes near it, in case its ground was made before it stood there. */
	private static void mend(Copy copy, ServerLevel level, List<CopySites.Placed> places) {
		CopyState.World state = CopyState.world(copy);
		for (CopySites.Placed place : places) {
			String key = place.key() + "@" + place.middleX() + "," + place.middleZ();
			if (state.rooms.contains(key) || level.players().stream().noneMatch(player -> Math.hypot(player.getX() - place.middleX(), player.getZ() - place.middleZ()) < MEND)) {
				continue;
			}
			if (CopyWorlds.sites(copy).mend(level, place)) {
				state.rooms.add(key);
				CopyState.changed();
			}
		}
	}

	private static List<ServerPlayer> around(ServerLevel level, Vec3 at, double range) {
		return level.players().stream().filter(player -> player.isAlive() && !player.isSpectator() && !player.isCreative() && player.position().distanceTo(at) < range).toList();
	}

	/** Whether the boss is there to be woken: not fighting already and not beaten a little while ago. */
	static boolean ready(Copy copy) {
		return System.currentTimeMillis() - CopyState.world(copy).bossDown >= REST_MS && fight(copy) == null;
	}

	static @Nullable CopyBoss fight(Copy copy) {
		for (BossFight fight : BossFight.active()) {
			if (fight instanceof CopyBoss boss && boss.copy() == copy) {
				return boss;
			}
		}
		return null;
	}

	/**
	 * Where the map should point somebody in a copy: at its boss while it is up, otherwise at the nearest place it wakes in. Null
	 * where there is none and once they have beaten it, since the way down is theirs by then.
	 */
	public static @Nullable Vec3 marker(ServerPlayer player) {
		Copy copy = Copies.of(player.level());
		if (copy == null || !CopyWorlds.isOpen(copy) || CopyLog.hasBeaten(player, copy)) {
			return null;
		}
		CopySites.Placed place = CopyWorlds.sites(copy).nearestBossPlace(player.getX(), player.getZ());
		if (place == null) {
			return null;
		}
		CopyBoss boss = fight(copy);
		if (boss != null && boss.boss() != null && boss.boss().isAlive() && boss.boss().level() == player.level()) {
			return boss.boss().position();
		}
		return Vec3.atBottomCenterOf(place.zone("boss"));
	}

	/** Starts the copy's boss at a spot. Null when there is none to start, otherwise the fight. */
	public static @Nullable CopyBoss start(Copy copy, ServerLevel level, Vec3 at) {
		CopyBoss boss = copy.boss(level, at, Math.max(1, around(level, at, CROWD).size()));
		if (boss != null) {
			boss.launch();
		}
		return boss;
	}

	/** The keeper is down: it goes on the file of everyone who fought it. The next copy still waits on the thin point and a desk. */
	static void beaten(CopyBoss fight) {
		Copy copy = fight.copy(), next = Copies.next(copy);
		CopyState.world(copy).bossDown = System.currentTimeMillis();
		CopyState.changed();
		for (ServerPlayer player : fight.winners()) {
			boolean first = CopyLog.note(player, CopyLog.of(player).beaten, copy);
			Notice.forget(player);
			if (!first) {
				continue;
			}
			if (next == null) {
				Txt.title(player, "&fThe keeper is down", "&7Nothing on this line is further down", 10, 90, 30);
			} else {
				Txt.title(player, "&aThe keeper is down", CopyLog.foundThinPoint(player, copy) ? "&7The thin point here is on your file" : "&7The thin point here is still out there", 10, 70, 20);
			}
			com.civilcraft.research.Research.autoResearch(player);
		}
	}
}

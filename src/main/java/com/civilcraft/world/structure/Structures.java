package com.civilcraft.world.structure;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.config.Config;
import com.civilcraft.core.data.JsonStore;
import com.civilcraft.core.guide.Cues;
import com.civilcraft.core.text.Sys;
import com.civilcraft.minimap.Minimap;
import com.civilcraft.world.boss.EventSites;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Prebuilt structures that turn up in the wild of the server world, from Ring I outward. While people are out there a new one goes up
 * every few minutes, within a cap. {@link Scout} finds the ground. Each placed site is kept with what was there before so it can be put
 * back (see {@link Placer}).
 */
public final class Structures {
	static final class Data {
		List<PlacedSite> sites = new ArrayList<>();
	}

	/** The drawings of today. The ones before update 2.0 were nought. */
	static final int EDITION = 2;
	static final int PERIOD = 20 * 15;
	static final int CUE_RADIUS = 300;
	static final int CUE_SECONDS = 60;
	/** A site keeps its pin on the minimap until opened or this long. */
	static final int PIN_TICKS = 20 * 60 * 30;
	/** Recycling leaves a site alone while anyone is within this many blocks. */
	static final int RECYCLE_SPACE = 256;

	private static final JsonStore<Data> STORE = JsonStore.open("structure_sites.json", Data.class, Data::new);
	private static final List<Placer.Work> JOBS = new ArrayList<>();
	private static final Map<String, Long> NEXT = new HashMap<>();

	private Structures() {
	}

	public static void init() {
		ServerLifecycleEvents.SERVER_STARTED.register(server -> {
			Tasks.every(PERIOD, Structures::tick);
			Tasks.every(Scout.STEP, Scout::step);
			Tasks.every(1, Structures::pump);
		});
		ServerLifecycleEvents.SERVER_STOPPED.register(server -> {
			JOBS.clear();
			NEXT.clear();
			Scout.stop();
		});
		UseBlockCallback.EVENT.register((player, level, hand, hit) -> {
			if (player instanceof ServerPlayer && level instanceof ServerLevel server && hand == InteractionHand.MAIN_HAND) {
				opened(server, hit.getBlockPos());
			}
			return InteractionResult.PASS;
		});
		// The stands are scenery: they cannot be hit, moved or stripped.
		AttackEntityCallback.EVENT.register((player, level, hand, entity, hit) ->
			entity.entityTags().contains(Placer.TAG) ? InteractionResult.FAIL : InteractionResult.PASS);
		UseEntityCallback.EVENT.register((player, level, hand, entity, hit) ->
			entity.entityTags().contains(Placer.TAG) ? InteractionResult.FAIL : InteractionResult.PASS);
		Minimap.addMarkers(Structures::markers);
		Guards.init();
		Held.init();
		StructureCommand.init();
	}

	// the record

	/** Every placed site, oldest first. */
	public static List<PlacedSite> sites() {
		return Collections.unmodifiableList(STORE.get().sites);
	}

	static void add(PlacedSite site) {
		STORE.get().sites.add(site);
		STORE.markDirty();
	}

	static void remove(PlacedSite site) {
		STORE.get().sites.remove(site);
		STORE.markDirty();
	}

	static void save() {
		STORE.markDirty();
	}

	static void queue(Placer.Work work) {
		JOBS.add(work);
	}

	private static void pump() {
		if (!JOBS.isEmpty()) {
			JOBS.removeIf(job -> job.step(Placer.BATCH));
		}
	}

	static String key(ServerLevel level) {
		return level.dimension().identifier().toString();
	}

	static @Nullable ServerLevel levelOf(PlacedSite site) {
		return Tasks.server().getLevel(ResourceKey.create(Registries.DIMENSION, Identifier.parse(site.dimension)));
	}

	/** The site nearest to {@code pos} in this level, or null if it has none. */
	public static @Nullable PlacedSite nearest(ServerLevel level, BlockPos pos) {
		PlacedSite best = null;
		double bestDistance = Double.MAX_VALUE;
		for (PlacedSite site : sites()) {
			if (site.dimension.equals(key(level))) {
				double distance = Math.hypot(site.centreX() - pos.getX(), site.centreZ() - pos.getZ());
				if (distance < bestDistance) {
					best = site;
					bestDistance = distance;
				}
			}
		}
		return best;
	}

	private static void opened(ServerLevel level, BlockPos pos) {
		long packed = pos.asLong();
		String key = key(level);
		for (PlacedSite site : sites()) {
			if (!site.opened && site.dimension.equals(key) && site.containers.contains(packed)) {
				site.opened = true;
				STORE.markDirty();
			}
		}
	}

	/** Pins for the minimap: sites in the overworld nobody has opened, after the cue's own pin has run out. */
	private static List<Minimap.Marker> markers() {
		List<Minimap.Marker> markers = new ArrayList<>();
		long now = Tasks.server().overworld().getGameTime();
		String overworld = key(Tasks.server().overworld());
		for (PlacedSite site : sites()) {
			long age = now - site.placedTick;
			if (!site.opened && site.dimension.equals(overworld) && Sites.wild(site.spec) && age >= CUE_SECONDS * 20 && age < PIN_TICKS) {
				markers.add(new Minimap.Marker(site.centreX(), site.centreZ(), Sites.name(site.spec)));
			}
		}
		return markers;
	}

	// the scheduler

	private static void tick() {
		if (!Config.get().structureSites) {
			return;
		}
		sites().stream().filter(Structures::gone).toList().forEach(Structures::remove);
		long now = Tasks.tick();
		List<ServerLevel> worlds = new ArrayList<>();
		worlds.add(Tasks.server().overworld());
		for (ServerLevel level : worlds) {
			List<ServerPlayer> players = level.players().stream().filter(player -> player.isAlive() && !player.isSpectator()).toList();
			if (players.isEmpty()) {
				continue;
			}
			String key = key(level);
			Long next = NEXT.get(key);
			if (next == null) {
				NEXT.put(key, Scout.first());
				continue;
			}
			if (Scout.busy()) {
				return;
			}
			PlacedSite old = Scout.outdated(level, players);
			if (old != null) {
				Scout.renew(level, old);
				return;
			}
			if (now < next) {
				continue;
			}
			Config config = Config.get();
			if (sites().stream().filter(site -> site.edition == EDITION && site.dimension.equals(key) && Sites.wild(site.spec)).count() >= config.placesOverworld) {
				if (config.structureRecycle) {
					recycleOldest(level, players);
				}
				continue;
			}
			Scout.near(level, players, () -> NEXT.put(key, Tasks.tick() + Scout.pause(config.placeEveryMinutes, players.size())), () -> NEXT.put(key, Scout.again()));
		}
	}

	/** A record from when the copies were made anew each time. They build their own structures now. */
	private static boolean gone(PlacedSite site) {
		return Identifier.parse(site.dimension).getPath().startsWith("copy_");
	}

	private static void recycleOldest(ServerLevel level, List<ServerPlayer> players) {
		String key = key(level);
		PlacedSite oldest = sites().stream().filter(site -> site.opened && site.dimension.equals(key) && Sites.wild(site.spec))
			.filter(site -> players.stream().noneMatch(player -> Math.hypot(player.getX() - site.centreX(), player.getZ() - site.centreZ()) < RECYCLE_SPACE))
			.min(Comparator.comparingLong(site -> site.placedTick)).orElse(null);
		if (oldest != null) {
			Placer.restore(level, oldest, false);
		}
	}

	/** The cue for people nearby and a dry line with the name, the distance and the way. */
	static void announce(ServerLevel level, String name, Vec3 at) {
		Cues.nearby(level, at, CUE_RADIUS, name, CUE_SECONDS);
		for (ServerPlayer player : level.players()) {
			double dx = at.x - player.getX();
			double dz = at.z - player.getZ();
			double distance = Math.hypot(dx, dz);
			if (distance <= CUE_RADIUS) {
				Sys.say(player, "Site logged: " + name + ". " + Math.round(distance) + " blocks " + EventSites.compass(dx, dz) + ".");
			}
		}
	}
}

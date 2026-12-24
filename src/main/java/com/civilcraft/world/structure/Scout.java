package com.civilcraft.world.structure;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.Tasks;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.protect.Protection;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ThreadLocalRandom;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.Container;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Finds the ground for the next old place of the server world. It picks land a little further than people see, has it made in the
 * background, tries the kinds that stand least often first and keeps the land loaded until the place is up. One piece of land at a time.
 *
 * <p>A place from before they were all drawn again is taken down and built anew where it stood, as long as nobody ever opened it or left
 * anything there.
 */
final class Scout {
	/** Ticks from one look to the next. */
	static final int STEP = 10;
	/** Blocks loaded on every side of the middle. */
	private static final int REACH = 104;
	private static final int NEAREST = 150;
	private static final int FURTHEST = 210;
	/** Pieces of land looked up on the map before one is made, and the most of its nine spots that may be water. */
	private static final int LANDS = 10;
	private static final int WET_MOST = 5;
	/** Spots tried for one kind in one look. */
	private static final int TRIES = 8;
	/** Land that is not there by then is given up, and so is a place that does not get finished. */
	private static final int PATIENCE = 20 * 90;
	/** With somebody closer than this an old place is left for later, so nobody sees it go. */
	private static final int UNSEEN = 176;

	private static @Nullable Scout now;

	private final ServerLevel level;
	private final int x;
	private final int z;
	private final @Nullable PlacedSite old;
	private final Runnable stands;
	private final Runnable nothing;
	private final List<Sites.Site> kinds;
	private int age;
	private boolean cleared;
	private boolean building;

	private Scout(ServerLevel level, int x, int z, @Nullable PlacedSite old, Runnable stands, Runnable nothing) {
		this.level = level;
		this.x = x;
		this.z = z;
		this.old = old;
		this.stands = stands;
		this.nothing = nothing;
		BlockPos capitol = Capitol.center();
		kinds = new ArrayList<>(Sites.allowed(Math.hypot(x - capitol.getX(), z - capitol.getZ())));
		Map<String, Integer> standing = new HashMap<>();
		Structures.sites().stream().filter(site -> site.edition == Structures.EDITION).forEach(site -> standing.merge(site.spec, 1, Integer::sum));
		Collections.shuffle(kinds);
		kinds.sort(Comparator.comparingInt(kind -> old != null && kind.id().equals(old.spec) ? -1 : standing.getOrDefault(kind.id(), 0)));
	}

	static boolean busy() {
		return now != null;
	}

	static void stop() {
		now = null;
	}

	/** Looks over land near one of these players. {@code stands} runs once something stands there and {@code nothing} when nothing fits. */
	static void near(ServerLevel level, List<ServerPlayer> players, Runnable stands, Runnable nothing) {
		List<ServerPlayer> out = players.stream().filter(player -> !Capitol.contains(level, player.blockPosition())).toList();
		if (out.isEmpty()) {
			return;
		}
		ThreadLocalRandom random = ThreadLocalRandom.current();
		ServerPlayer player = out.get(random.nextInt(out.size()));
		int[] best = null;
		int least = Integer.MAX_VALUE;
		for (int i = 0; i < LANDS && least > 0; i++) {
			double angle = random.nextDouble(Math.PI * 2);
			double far = random.nextDouble(NEAREST, FURTHEST);
			int[] at = {(int) Math.floor(player.getX() + Math.cos(angle) * far), (int) Math.floor(player.getZ() + Math.sin(angle) * far)};
			int wet = wet(level, at[0], at[1]);
			if (wet < least) {
				least = wet;
				best = at;
			}
		}
		if (best == null || least > WET_MOST) {
			nothing.run();
			return;
		}
		begin(new Scout(level, best[0], best[1], null, stands, nothing));
	}

	/** How many of nine spots of a piece of land the map shows as sea or river. The map is known before the land is made. */
	private static int wet(ServerLevel level, int x, int z) {
		int wet = 0;
		var map = level.getChunkSource().getGenerator().getBiomeSource().createUncachedResolver(level.getChunkSource().randomState());
		for (int dx = -1; dx <= 1; dx++) {
			for (int dz = -1; dz <= 1; dz++) {
				var biome = map.getNoiseBiome(x + dx * 60 >> 2, 16, z + dz * 60 >> 2);
				wet += biome.is(BiomeTags.IS_OCEAN) || biome.is(BiomeTags.IS_RIVER) ? 1 : 0;
			}
		}
		return wet;
	}

	/** Takes down a place from before they were drawn again and builds one where it stood. */
	static void renew(ServerLevel level, PlacedSite old) {
		Runnable quiet = () -> {
		};
		begin(new Scout(level, (int) old.centreX(), (int) old.centreZ(), old, quiet, quiet));
	}

	private static void begin(Scout scout) {
		if (!scout.kinds.isEmpty()) {
			now = scout;
		}
	}

	/** The oldest place of a level that was never opened and never drawn again, or null. */
	static @Nullable PlacedSite outdated(ServerLevel level, List<ServerPlayer> players) {
		String key = Structures.key(level);
		for (PlacedSite site : Structures.sites()) {
			Sites.Site kind = Sites.get(site.spec);
			if (site.edition == 0 && !site.opened && kind != null && kind.wild() && site.dimension.equals(key)
				&& players.stream().noneMatch(player -> Math.hypot(player.getX() - site.centreX(), player.getZ() - site.centreZ()) < UNSEEN)) {
				return site;
			}
		}
		return null;
	}

	/** Every {@link #STEP} ticks. */
	static void step() {
		Scout scout = now;
		if (scout == null) {
			return;
		}
		scout.age += STEP;
		if (scout.age > PATIENCE) {
			scout.leave();
			return;
		}
		if (!Held.ask(scout.level, scout.x, scout.z, REACH, STEP * 3) || scout.building) {
			return;
		}
		if (scout.old != null && !scout.cleared) {
			scout.clear(scout.old);
			return;
		}
		scout.look();
	}

	private void leave() {
		now = null;
		nothing.run();
	}

	private void clear(PlacedSite site) {
		if (lived(level, site)) {
			site.edition = 1;
			Structures.save();
			now = null;
			return;
		}
		cleared = true;
		Placer.restore(level, site, true);
	}

	/** Whether somebody has moved into a place: it lies on somebody's land by now or holds things that were not put there with it. */
	static boolean lived(ServerLevel level, PlacedSite site) {
		BlockPos middle = BlockPos.containing(site.centreX(), site.y + 1, site.centreZ());
		if (!Protection.allowsExplosion(level, middle)) {
			return true;
		}
		for (int chunkX = site.x >> 4; chunkX <= (site.x + site.width - 1) >> 4; chunkX++) {
			for (int chunkZ = site.z >> 4; chunkZ <= (site.z + site.depth - 1) >> 4; chunkZ++) {
				LevelChunk chunk = level.getChunk(chunkX, chunkZ);
				for (Map.Entry<BlockPos, BlockEntity> each : chunk.getBlockEntities().entrySet()) {
					BlockPos at = each.getKey();
					if (at.getX() >= site.x && at.getX() < site.x + site.width && at.getZ() >= site.z && at.getZ() < site.z + site.depth && at.getY() >= site.minY && at.getY() <= site.maxY
						&& each.getValue() instanceof Container box && !box.isEmpty() && !site.containers.contains(at.asLong())) {
						return true;
					}
				}
			}
		}
		return false;
	}

	/** Tries one kind. The next one has its turn with the next look, so no tick has to do it all. */
	private void look() {
		if (kinds.isEmpty()) {
			leave();
			return;
		}
		Sites.Site kind = kinds.removeFirst();
		StructureSpec spec = StructureSpec.load(kind.id());
		if (spec == null) {
			return;
		}
		ThreadLocalRandom random = ThreadLocalRandom.current();
		for (int i = 0; i < TRIES; i++) {
			int rotation = random.nextInt(4);
			// It has to fit in what is loaded, with the land that is worked to meet it.
			int room = Math.max(0, REACH - Math.max(Placer.width(spec, rotation), Placer.depth(spec, rotation)) / 2 - Placer.BANK - 1);
			int cx = x + random.nextInt(-room, room + 1);
			int cz = z + random.nextInt(-room, room + 1);
			if (old != null && i < 4) {
				rotation = i;
				cx = x;
				cz = z;
			}
			Placer.Plan plan = Placer.check(level, spec, rotation, cx, cz, true).plan();
			if (plan != null) {
				build(kind, plan);
				return;
			}
		}
	}

	private void build(Sites.Site kind, Placer.Plan plan) {
		building = true;
		Placer.place(plan, false, () -> {
			if (now == this) {
				now = null;
			}
			stands.run();
			CivilCraft.LOGGER.info("{} stands at {} {}{}", kind.name(), plan.centreX(), plan.centreZ(), old == null ? "" : ", where an older one did");
			Structures.announce(level, kind.name(), new Vec3(plan.centreX() + 0.5, plan.base() + 1, plan.centreZ() + 0.5));
		});
	}

	/** How long until the next one, in ticks, with this many people about. */
	static long pause(int minutes, int people) {
		return minutes * 20L * 60 / Math.clamp(people, 1, 3);
	}

	/** Land that suited nothing: the sea, a mountain. The next look is somewhere else and a while later, since the land for it may have to be made. */
	static long again() {
		return Tasks.tick() + 20 * 60 * 2;
	}

	/** When it is next due once a server is up. */
	static long first() {
		return Tasks.tick() + ThreadLocalRandom.current().nextInt(20 * 60 * 2, 20 * 60 * 4);
	}
}

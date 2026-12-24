package com.civilcraft.world.copies.piece;

import com.civilcraft.CivilCraft;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

/**
 * Shows the {@link Mover}s of a world's set pieces near the people in it, once a second. Each person gets the nearest few spots
 * and the world a fixed number in all, so a pit of ten thousand figures costs the same as a pit of ten.
 */
public final class Motion {
	/** How near a spot has to be to somebody to be shown. */
	public static final int RANGE = 64;
	/** Spots shown for one person. */
	public static final int PER_PERSON = 6;
	/** Spots shown in one world, whoever is there. */
	public static final int PER_WORLD = 24;
	/** Display elements one spot may use. A mover that asks for more is never shown. */
	public static final int MOST_ELEMENTS = 8;

	/** One spot of one mover, numbered across every piece of the world in order. */
	record Want(int mover, BlockPos spot, double distance) {
		long key() {
			return spot.asLong() * 31 + mover;
		}
	}

	private static final Map<ServerLevel, Map<Long, Scene>> SHOWN = new HashMap<>();

	private Motion() {
	}

	static List<Mover> movers(List<SetPiece> pieces) {
		List<Mover> all = new ArrayList<>();
		pieces.forEach(piece -> all.addAll(piece.movers()));
		return all;
	}

	/** Which spots to show for people standing at {@code people}: each person's nearest, then the nearest of those, within the budget. */
	static List<Want> choose(List<SetPiece> pieces, List<Vec3> people) {
		List<Mover> movers = movers(pieces);
		Map<Long, Want> chosen = new LinkedHashMap<>();
		for (Vec3 person : people) {
			int x = (int) Math.floor(person.x), z = (int) Math.floor(person.z);
			List<Want> near = new ArrayList<>();
			for (int i = 0; i < movers.size(); i++) {
				Mover mover = movers.get(i);
				if (mover.elements() < 1 || mover.elements() > MOST_ELEMENTS) {
					continue;
				}
				int index = i;
				mover.spots(x, z, RANGE, spot -> {
					double distance = Math.sqrt(spot.distToCenterSqr(person));
					if (distance <= RANGE) {
						near.add(new Want(index, spot.immutable(), distance));
					}
				});
			}
			near.sort(Comparator.comparingDouble(Want::distance));
			for (Want want : near.subList(0, Math.min(PER_PERSON, near.size()))) {
				chosen.merge(want.key(), want, (a, b) -> a.distance() <= b.distance() ? a : b);
			}
		}
		return chosen.values().stream().sorted(Comparator.comparingDouble(Want::distance)).limit(PER_WORLD).toList();
	}

	/** Starts what should be shown in a world and stops what should not. */
	public static void tick(ServerLevel level, List<SetPiece> pieces) {
		List<Mover> movers = movers(pieces);
		Map<Long, Scene> shown = SHOWN.computeIfAbsent(level, key -> new HashMap<>());
		if (movers.isEmpty() && shown.isEmpty()) {
			return;
		}
		List<Vec3> people = level.players().stream().filter(player -> !player.isSpectator()).map(ServerPlayer::position).toList();
		List<Want> wanted = movers.isEmpty() || people.isEmpty() ? List.of() : choose(pieces, people);
		Map<Long, Want> keep = new HashMap<>();
		wanted.forEach(want -> keep.put(want.key(), want));
		for (Iterator<Map.Entry<Long, Scene>> it = shown.entrySet().iterator(); it.hasNext(); ) {
			Map.Entry<Long, Scene> entry = it.next();
			if (!keep.containsKey(entry.getKey()) || entry.getValue().isEnded()) {
				entry.getValue().stop();
				it.remove();
			}
		}
		for (Want want : wanted) {
			if (shown.containsKey(want.key())) {
				continue;
			}
			Mover mover = movers.get(want.mover());
			Scene scene = Scene.at(level, Vec3.atBottomCenterOf(want.spot())).budget(SceneVfx.Kind.COSMETIC, mover.elements());
			try {
				mover.show(scene, want.spot());
			} catch (RuntimeException error) {
				CivilCraft.LOGGER.error("A set piece's mover failed at {}", want.spot(), error);
				scene.stop();
				continue;
			}
			shown.put(want.key(), scene.start());
		}
	}

	/** Stops everything shown in a world that is closing. */
	public static void forget(ServerLevel level) {
		Map<Long, Scene> shown = SHOWN.remove(level);
		if (shown != null) {
			shown.values().forEach(Scene::stop);
		}
	}
}

package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The town of C12: its size, its specs, its three named spots, that people can walk from a gate to the forum, the bakery and the wall, and that it comes out the same in any order. */
class RomanTownTest {
	private static final int BASE = 76;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 512;
	private static final int X = 1250;
	private static final int Z = 40;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	static SetPiece town() {
		return RomanTown.town(X, Z, BASE, new RomanTown.Palette(Blk.of("stone"), Blk.of("white_concrete"), Blk.of("red_terracotta"), Blk.of("terracotta")));
	}

	static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("stone"), grass = Blk.of("grass_block");

			@Override
			public int surface(int x, int z) {
				return piece.surface(x, z, 70);
			}

			@Override
			public int biome(int x, int z) {
				return 0;
			}

			@Override
			public void column(Column c) {
				c.fill(c.minY, 69, stone);
				c.set(70, grass);
			}

			@Override
			public List<SetPiece> pieces() {
				return List.of(piece);
			}
		};
	}

	/** A block map of a box of the town, cells counted from the first corner. */
	static final class Voxels {
		final int x0, x1, z0, z1, y0 = BASE - 6, y1 = BASE + 46;
		final int sx, sz, sy = y1 - y0 + 1;
		final BlockState[] states;

		Voxels(SetPiece piece, int lx0, int lx1, int lz0, int lz1) {
			x0 = X + lx0;
			x1 = X + lx1;
			z0 = Z + lz0;
			z1 = Z + lz1;
			sx = x1 - x0 + 1;
			sz = z1 - z0 + 1;
			states = new BlockState[sx * sz * sy];
			Land land = land(piece);
			for (int x = x0; x <= x1; x++) {
				for (int z = z0; z <= z1; z++) {
					BlockState[] column = Columns.one(land, x, z, MIN_Y, HEIGHT);
					for (int y = y0; y <= y1; y++) {
						states[index(x, y, z)] = column[y - MIN_Y];
					}
				}
			}
		}

		int index(int x, int y, int z) {
			return ((x - x0) * sz + (z - z0)) * sy + (y - y0);
		}

		boolean in(int x, int y, int z) {
			return x >= x0 && x <= x1 && z >= z0 && z <= z1 && y >= y0 && y <= y1;
		}

		BlockState at(int x, int y, int z) {
			return in(x, y, z) ? states[index(x, y, z)] : Blk.of("air");
		}
	}

	private static final Map<BlockState, boolean[]> KINDS = new IdentityHashMap<>();

	private static boolean[] kind(BlockState state) {
		return KINDS.computeIfAbsent(state, s -> {
			boolean fluid = !s.getFluidState().isEmpty();
			var shape = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
			double top = shape.isEmpty() ? 0 : shape.max(net.minecraft.core.Direction.Axis.Y);
			return new boolean[] {!fluid && (shape.isEmpty() || top < 0.2), !fluid && top >= 0.4 && top <= 1.0};
		});
	}

	private static boolean free(Voxels v, int x, int y, int z) {
		return kind(v.at(x, y, z))[0];
	}

	private static boolean stand(Voxels v, int x, int y, int z) {
		return free(v, x, y, z) && free(v, x, y + 1, z) && kind(v.at(x, y - 1, z))[1];
	}

	private static boolean[] reach(Voxels v, int sx, int sy, int sz) {
		boolean[] seen = new boolean[v.states.length];
		ArrayDeque<int[]> queue = new ArrayDeque<>();
		queue.add(new int[] {sx, sy, sz});
		seen[v.index(sx, sy, sz)] = true;
		int[][] steps = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
		while (!queue.isEmpty()) {
			int[] at = queue.poll();
			for (int[] s : steps) {
				int nx = at[0] + s[0], nz = at[2] + s[1];
				for (int dy : new int[] {0, 1, -1, -2, -3}) {
					int ny = at[1] + dy;
					if (!v.in(nx, ny, nz) || !stand(v, nx, ny, nz)) {
						continue;
					}
					if (dy == 1 && !free(v, at[0], at[1] + 2, at[2])) {
						continue;
					}
					if (dy < 0 && !(free(v, nx, at[1], nz) && free(v, nx, at[1] + 1, nz))) {
						continue;
					}
					int i = v.index(nx, ny, nz);
					if (!seen[i]) {
						seen[i] = true;
						queue.add(new int[] {nx, ny, nz});
					}
					break;
				}
			}
		}
		return seen;
	}

	private static boolean near(Voxels v, boolean[] seen, int x, int y, int z, int radius) {
		for (int dx = -radius; dx <= radius; dx++) {
			for (int dz = -radius; dz <= radius; dz++) {
				for (int dy = -2; dy <= 2; dy++) {
					if (v.in(x + dx, y + dy, z + dz) && seen[v.index(x + dx, y + dy, z + dz)]) {
						return true;
					}
				}
			}
		}
		return false;
	}

	@Test
	void theTownIsSixteenHundredByAThousandAndFitsTheWorld() {
		SetPiece town = town();
		Box plan = town.shapes().getFirst().plan();
		assertTrue(Math.abs(plan.sizeX() - 1600) <= 4, "1600 across: " + plan.sizeX());
		assertTrue(Math.abs(plan.sizeZ() - 1000) <= 4, "1000 deep: " + plan.sizeZ());
		assertTrue(town.bounds().minY() >= MIN_Y && town.bounds().maxY() < MIN_Y + HEIGHT, "it fits in a copy's height");
	}

	@Test
	void everySpecTheTownLaysIsThereAndFitsItsBlock() {
		for (String id : RomanTown.specs()) {
			StructureSpec spec = StructureSpec.load(id);
			assertNotNull(spec, id);
			assertTrue(spec.sizeX() <= 56 && spec.sizeZ() <= 40, id + " fits a block of 56 by 40");
		}
	}

	@Test
	void theTownHasTwentyFourPlansThatAreNotAllTheSame() {
		assertEquals(24, RomanTown.INSULAE);
		java.util.Set<Integer> sizes = new java.util.HashSet<>();
		for (int i = 0; i < RomanTown.INSULAE; i++) {
			sizes.add(StructureSpec.load(RomanTown.specs().get(i)).hashCode());
		}
		assertEquals(24, sizes.size(), "24 different plans");
	}

	@Test
	void theNamedSpotsStandOnFloorsAndTheOvenHearthIsFree() {
		SetPiece town = town();
		Voxels v = new Voxels(town, -80, 220, -70, 110);
		for (String name : List.of("subject", "post", "thin")) {
			BlockPos at = town.zone(name);
			assertNotNull(at, name);
			assertTrue(town.bounds().covers(at.getX(), at.getZ()), name + " is inside the piece");
			assertTrue(stand(v, at.getX(), at.getY(), at.getZ()), name + " is a floor with room above: " + v.at(at.getX(), at.getY() - 1, at.getZ()));
		}
	}

	@Test
	void aWalkerGetsFromTheForumToTheCounterAndTheOven() {
		SetPiece town = town();
		Voxels v = new Voxels(town, -80, 220, -70, 110);
		boolean[] seen = reach(v, X + 30, BASE + 1, Z + 20);
		for (String name : List.of("subject", "post", "thin")) {
			BlockPos at = town.zone(name);
			assertTrue(near(v, seen, at.getX(), at.getY(), at.getZ(), 2), name + " can be walked to from the forum");
		}
		BlockPos temple = new BlockPos(X, BASE + 6, Z - 30);
		assertTrue(near(v, seen, temple.getX(), temple.getY(), temple.getZ(), 3), "the temple's podium can be climbed");
	}

	@Test
	void aWalkerGetsInAtTheWestGateAndUpOntoTheWall() {
		SetPiece town = town();
		Voxels v = new Voxels(town, -840, -700, -30, 40);
		boolean[] seen = reach(v, X - 830, BASE + 1, Z);
		assertTrue(near(v, seen, X - 710, BASE + 1, Z, 2), "through the gate and along the street");
		assertTrue(near(v, seen, X - 797, BASE + 11, Z - 10, 2), "up a stair and on the wall walk beside the gate");
	}

	@Test
	void everyColumnComesOutTheSameInAnyOrder() {
		SetPiece town = town();
		Land land = land(town);
		Random random = new Random(7);
		List<int[]> spots = new ArrayList<>();
		for (int i = 0; i < 90; i++) {
			spots.add(new int[] {X + random.nextInt(1500) - 750, Z + random.nextInt(900) - 450});
		}
		List<BlockState[]> first = new ArrayList<>();
		for (int[] s : spots) {
			first.add(Columns.one(land, s[0], s[1], MIN_Y, HEIGHT));
		}
		List<Integer> order = new ArrayList<>();
		for (int i = 0; i < spots.size(); i++) {
			order.add(i);
		}
		Collections.shuffle(order, random);
		for (int i : order) {
			assertArrayEquals(first.get(i), Columns.one(land, spots.get(i)[0], spots.get(i)[1], MIN_Y, HEIGHT), "column " + i);
		}
	}
}

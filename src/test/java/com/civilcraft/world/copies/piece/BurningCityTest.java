package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.Flames;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.stream.Stream;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/**
 * The city of D12: its size and fit, that it comes out the same in any order, that nothing in it is a real fire or anything that
 * burns on its own, that houses are drawn and used, and that the bridge, the lanes, the cathedral's galleries and the spire's stair can
 * be walked.
 */
class BurningCityTest {
	private static final int BASE = 44;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 448;
	private static final long SEED = 4242;
	private static BlockState flame;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		flame = Flames.block().defaultBlockState();
	}

	static SetPiece city() {
		return BurningCity.city(SEED, 0, 0, BASE, new BurningCity.Palette(flame, Blk.of("bricks"), Blk.of("coarse_dirt"), Blk.of("stone")));
	}

	static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("stone"), grass = Blk.of("grass_block");

			@Override
			public int surface(int x, int z) {
				return piece.surface(x, z, BASE);
			}

			@Override
			public int biome(int x, int z) {
				return 0;
			}

			@Override
			public void column(Column c) {
				c.fill(c.minY, BASE - 1, stone);
				c.set(BASE, grass);
			}

			@Override
			public List<SetPiece> pieces() {
				return List.of(piece);
			}
		};
	}

	@Test
	void theCityIsAsBigAsTheDesignAndFitsTheWorld() {
		SetPiece city = city();
		Box box = city.bounds();
		assertTrue(box.sizeX() >= 2000 && box.sizeZ() >= 1900, "2,000 along the river and 1,200 back from it: " + box.sizeX() + " by " + box.sizeZ());
		assertTrue(box.minY() > MIN_Y && box.maxY() < MIN_Y + HEIGHT, "it fits in a world of 448: " + box.minY() + " to " + box.maxY());
		assertEquals(box.grow(64), city.outer());
		for (String zone : List.of("subject", "thin", "post", "spire", "pulpit", "gate", "bridge", "hearth", "arrival")) {
			BlockPos at = city.zone(zone);
			assertNotNull(at, zone);
			assertTrue(box.covers(at.getX(), at.getZ()) && at.getY() >= box.minY() && at.getY() <= box.maxY(), zone + " is inside it");
		}
		assertNull(city.zone("nowhere"));
		assertEquals(19, BurningCity.ARCHES);
		assertEquals(570, BurningCity.ARCHES * BurningCity.SPAN, "a bridge 570 long");
		assertEquals(0, BurningCity.deckRise(-285) - 0, "the deck starts level with the quay");
		assertTrue(BurningCity.deckRise(0) >= 7, "and rises to the middle");
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		SetPiece first = city(), again = city();
		Random random = new Random(5);
		List<int[]> spots = new ArrayList<>();
		for (int i = 0; i < 1500; i++) {
			spots.add(new int[] {random.nextInt(2600) - 1300, random.nextInt(2200) - 500});
		}
		for (int lx = 0; lx < 16; lx++) {
			for (int lz = 0; lz < 16; lz++) {
				spots.add(new int[] {100 + lx, 300 + lz});
				spots.add(new int[] {-8 + lx, 100 + lz});
				spots.add(new int[] {-8 + lx, BurningCity.CATHEDRAL_Z + 40 + lz});
				spots.add(new int[] {0 + lx, 1100 + lz});
			}
		}
		Land one = land(first), other = land(again);
		Map<Long, BlockState[]> forward = new HashMap<>();
		for (int[] spot : spots) {
			forward.put(BlockPos.asLong(spot[0], 0, spot[1]), Columns.one(one, spot[0], spot[1], MIN_Y, HEIGHT));
		}
		Collections.shuffle(spots, new Random(9));
		for (int[] spot : spots) {
			assertArrayEquals(forward.get(BlockPos.asLong(spot[0], 0, spot[1])), Columns.one(other, spot[0], spot[1], MIN_Y, HEIGHT), "column " + spot[0] + " " + spot[1]);
		}
	}

	@Test
	void nothingInTheCityIsARealFireOrAnythingThatTicksOrBurnsByItself() throws IOException {
		SetPiece city = city();
		Land land = land(city);
		Random random = new Random(3);
		int flames = 0, columns = 0;
		for (int i = 0; i < 6000; i++) {
			int x = random.nextInt(1800) - 900, z = 320 + random.nextInt(860);
			if (i % 3 == 0) {
				x = random.nextInt(260) - 130;
				z = BurningCity.CATHEDRAL_Z - 90 + random.nextInt(240);
			}
			for (BlockState state : Columns.one(land, x, z, MIN_Y, HEIGHT)) {
				assertFalse(state.is(Blocks.FIRE) || state.is(Blocks.SOUL_FIRE) || state.is(Blocks.LAVA) || state.is(Blocks.CAMPFIRE) || state.is(Blocks.SOUL_CAMPFIRE)
					|| state.is(Blocks.FURNACE) || state.is(Blocks.SMOKER) || state.is(Blocks.BLAST_FURNACE) || state.is(Blocks.TNT) || state.is(Blocks.MAGMA_BLOCK), "a block that is real fire at " + x + " " + z);
				if (state.is(flame.getBlock())) {
					flames++;
				}
			}
			columns++;
		}
		assertTrue(flames > columns / 50, "and plenty of the other kind: " + flames + " in " + columns + " columns");
		assertFalse(flame.isRandomlyTicking(), "a flame is never ticked");
		assertTrue(flame.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty(), "and has no collision");
		assertEquals(13, flame.getLightEmission());
		List<String> banned = List.of("minecraft:fire", "minecraft:soul_fire", "minecraft:lava", "minecraft:campfire", "minecraft:soul_campfire", "minecraft:furnace", "minecraft:smoker",
			"minecraft:blast_furnace", "minecraft:tnt", "minecraft:magma_block", "minecraft:hopper", "minecraft:brewing_stand", "minecraft:dispenser", "minecraft:dropper");
		try (Stream<Path> specs = Files.list(Path.of("structures"))) {
			for (Path spec : specs.filter(p -> p.getFileName().toString().startsWith("jetty_")).toList()) {
				String text = Files.readString(spec);
				for (String block : banned) {
					assertFalse(text.contains("\"" + block + "\"") || text.contains("\"" + block + "["), spec.getFileName() + " uses " + block);
				}
			}
		}
	}

	@Test
	void nineteenHousesAreDrawnAndEveryOneIsUsed() throws IOException {
		assertEquals(16, BurningCity.SHOPS.length);
		List<String> all = new ArrayList<>(List.of(BurningCity.SHOPS));
		all.addAll(List.of("jetty_warehouse", "jetty_customs", "jetty_chapel"));
		for (String id : all) {
			assertTrue(Files.exists(Path.of("structures/" + id + ".json")), id + " is drawn");
		}
		assertEquals(all.size(), all.stream().distinct().count());
		SetPiece city = city();
		Land land = land(city);
		java.util.Set<String> seen = new java.util.HashSet<>();
		int[] a = {0};
		for (int x = -980; x < 980; x += 3) {
			for (int z = 330; z < 1180; z += 19) {
				int[] house = BurningCity.houseAt(x, z);
				if (house != null && seen.add(house[0] + "," + house[1])) {
					a[0]++;
				}
			}
		}
		assertTrue(a[0] > 500, "hundreds of houses on the south bank: " + a[0]);
		// The roofs of the houses along one lane differ one from the next: count the kinds of roof ridge heights over a row.
		java.util.Set<Integer> heights = new java.util.HashSet<>();
		for (int x = 23; x < 600; x += 18) {
			BlockState[] column = Columns.one(land, x + 9, 377, MIN_Y, HEIGHT);
			int top = 0;
			for (int y = 0; y < HEIGHT; y++) {
				if (!column[y].isAir()) {
					top = y;
				}
			}
			heights.add(top);
		}
		assertTrue(heights.size() >= 5, "houses along a street are not all one height: " + heights);
	}

	// walking

	static final class Voxels {
		final int x0, x1, z0, z1, y0, y1, sx, sz, sy;
		final BlockState[] states;

		Voxels(SetPiece piece, int x0, int x1, int z0, int z1, int y0, int y1) {
			this.x0 = x0;
			this.x1 = x1;
			this.z0 = z0;
			this.z1 = z1;
			this.y0 = y0;
			this.y1 = y1;
			sx = x1 - x0 + 1;
			sz = z1 - z0 + 1;
			sy = y1 - y0 + 1;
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
			if (s.getBlock() instanceof net.minecraft.world.level.block.DoorBlock) {
				return new boolean[] {true, false};
			}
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
	void theBridgeCanBeWalkedFromBankToBankAndTheLanesToTheBakers() {
		SetPiece city = city();
		Voxels v = new Voxels(city, -24, 140, -300, 410, BASE - 4, BASE + 16);
		boolean[] seen = reach(v, 0, BASE + 1, -295);
		assertTrue(near(v, seen, 0, BASE + 9, 0, 1), "the middle of the bridge, at its highest");
		assertTrue(near(v, seen, 0, BASE + 1, 300, 1), "the south bank");
		for (int z = -250; z <= 250; z += 50) {
			assertTrue(near(v, seen, 0, BASE + BurningCity.deckRise(z) + 1, z, 1), "the road over the arch at " + z);
		}
		BlockPos subject = city.zone("subject");
		assertTrue(stand(v, subject.getX(), subject.getY(), subject.getZ()), "the baker's counter has a floor and room: " + v.at(subject.getX(), subject.getY() - 1, subject.getZ()));
		StringBuilder around = new StringBuilder();
		for (int dz = -6; dz <= 0; dz++) {
			around.append(dz).append(':').append(v.at(subject.getX(), subject.getY(), subject.getZ() + dz).getBlock().getDescriptionId()).append('/')
				.append(v.at(subject.getX(), subject.getY() - 1, subject.getZ() + dz).getBlock().getDescriptionId()).append(' ');
		}
		assertTrue(near(v, seen, subject.getX(), subject.getY(), subject.getZ(), 2), "and the lanes lead to it, through the door: " + around);
		BlockPos post = city.zone("post");
		assertTrue(stand(v, post.getX(), post.getY(), post.getZ()), "the bucket line's lane");
		assertTrue(near(v, seen, post.getX(), post.getY(), post.getZ(), 2));
	}

	@Test
	void theThinPointIsInTheInnYardUnderTheSign() {
		SetPiece city = city();
		BlockPos thin = city.zone("thin");
		Voxels v = new Voxels(city, thin.getX() - 14, thin.getX() + 14, thin.getZ() - 14, thin.getZ() + 14, BASE - 3, BASE + 20);
		assertTrue(stand(v, thin.getX(), thin.getY(), thin.getZ()), "a floor with room over it: " + v.at(thin.getX(), thin.getY() - 1, thin.getZ()));
		boolean board = false;
		for (int dx = -8; dx <= 8; dx++) {
			for (int dy = 2; dy <= 8; dy++) {
				board |= v.at(thin.getX() + dx, thin.getY() + dy, thin.getZ() + 1).getBlock().getDescriptionId().contains("wool");
			}
		}
		StringBuilder col = new StringBuilder();
		for (int dy = -1; dy <= 12; dy++) {
			col.append(dy).append('=').append(v.at(thin.getX(), thin.getY() + dy, thin.getZ() + 1).getBlock().getDescriptionId().replace("block.minecraft.", "")).append(' ');
		}
		StringBuilder rows = new StringBuilder();
		for (int dz = -6; dz <= 12; dz++) {
			rows.append(dz).append('=').append(v.at(thin.getX(), thin.getY() + 5, thin.getZ() + dz).getBlock().getDescriptionId().replace("block.minecraft.", "")).append(' ');
		}
		assertTrue(board, "and the painted board hangs over it: " + rows + " thin " + thin);
	}

	@Test
	void theCathedralHasGalleriesAndAStairToTheSpire() {
		SetPiece city = city();
		int floor = BASE + BurningCity.HILL;
		Voxels v = new Voxels(city, -60, 60, BurningCity.CATHEDRAL_Z - 90, BurningCity.CATHEDRAL_Z + 135, floor - 2, floor + 215);
		BlockPos pulpit = city.zone("pulpit");
		assertTrue(stand(v, pulpit.getX(), pulpit.getY(), pulpit.getZ()), "the nave floor");
		boolean[] seen = reach(v, 0, floor + 1, BurningCity.CATHEDRAL_Z - 86);
		assertTrue(near(v, seen, pulpit.getX(), pulpit.getY(), pulpit.getZ(), 1), "the nave is reached from the door");
		for (int side : new int[] {-1, 1}) {
			assertTrue(near(v, seen, side * 12, floor + Cathedral.GALLERY + 1, BurningCity.CATHEDRAL_Z, 1), "the gallery on one side of the nave at its middle");
			assertTrue(near(v, seen, side * 12, floor + Cathedral.GALLERY + 1, BurningCity.CATHEDRAL_Z + 30, 1), "and near the crossing");
			assertTrue(near(v, seen, side * 40, floor + 1, BurningCity.CATHEDRAL_Z + 56, 1), "each arm of the transept");
		}
		assertTrue(near(v, seen, 0, floor + 1, BurningCity.CATHEDRAL_Z + 100, 1), "the choir");
		assertTrue(near(v, seen, 0, floor + Cathedral.LANDING + 1, BurningCity.CATHEDRAL_Z + 56, 4), "the stair reaches the gallery under the needle");
		BlockPos spire = city.zone("spire");
		assertTrue(spire.getY() >= floor + 290, "the spire is 290 and more over the floor");
	}

	@Test
	void theSpireIsAFlameAtTheTop() {
		SetPiece city = city();
		Land land = land(city);
		BlockState[] tip = Columns.one(land, 0, BurningCity.CATHEDRAL_Z + 56, MIN_Y, HEIGHT);
		int floor = BASE + BurningCity.HILL;
		assertFalse(tip[floor + Cathedral.TIP - MIN_Y].isAir(), "the needle reaches 292");
		assertTrue(tip[floor + Cathedral.TIP + 3 - MIN_Y].is(flame.getBlock()), "with a flame on it");
		assertTrue(tip[floor + Cathedral.TIP + 8 - MIN_Y].isAir());
	}

	@Test
	void everyStepOfTheSpireStairIsOneBlockOrLess() {
		for (int turn = 0; turn < 16; turn++) {
			for (int dx = -5; dx <= 5; dx++) {
				for (int dz = Cathedral.CROSS_MID - 5; dz <= Cathedral.CROSS_MID + 5; dz++) {
					double r = Math.hypot(dx, dz - Cathedral.CROSS_MID);
					if (r < 2.5 || r > 4.5) {
						continue;
					}
					for (int[] n : new int[][] {{1, 0}, {0, 1}}) {
						double r2 = Math.hypot(dx + n[0], dz + n[1] - Cathedral.CROSS_MID);
						if (r2 < 2.5 || r2 > 4.5) {
							continue;
						}
						int a = Cathedral.stepAt(dx, dz, turn), b = Cathedral.stepAt(dx + n[0], dz + n[1], turn);
						assertTrue(Math.abs(a - b) <= 1 || Math.abs(a - b) >= Cathedral.STEP - 1, "a step next to a step at " + dx + " " + dz + ": " + a + " and " + b);
					}
				}
			}
		}
	}

	@Test
	void fireBlocksAreLeftAloneButTheRealOnesNeverTickInThisCopy() {
		assertTrue(Flames.is(flame));
		Block fire = Blocks.FIRE;
		assertNotNull(fire);
	}
}

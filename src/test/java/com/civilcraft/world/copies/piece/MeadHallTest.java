package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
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

/** The hall of G2: its size, its zones, that every part of it can be walked to and that it comes out the same in any order. */
class MeadHallTest {
	private static final int BASE = 112;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 384;
	private static final int X = 1000;
	private static final int Z = -2000;
	private static MeadHall.Palette PALETTE;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		PALETTE = new MeadHall.Palette(Blk.of("stone_bricks"), Blk.of("copper_block"), Blk.of("grass_block"), Blk.of("coarse_dirt"));
	}

	static SetPiece hall() {
		return MeadHall.hall(X, Z, BASE, PALETTE);
	}

	static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("stone"), grass = Blk.of("grass_block");

			private int own(int x, int z) {
				return 100 + (int) Math.round(9 * Math.sin(x / 70.0) + 6 * Math.cos(z / 50.0));
			}

			@Override
			public int surface(int x, int z) {
				return piece.surface(x, z, own(x, z));
			}

			@Override
			public int biome(int x, int z) {
				return 0;
			}

			@Override
			public void column(Column c) {
				int top = own(c.x, c.z);
				c.fill(c.minY, top - 1, stone);
				c.set(top, grass);
			}

			@Override
			public List<SetPiece> pieces() {
				return List.of(piece);
			}
		};
	}

	/** A block map of the hall, cells from the first corner, the way a walker sees it. */
	static final class Voxels {
		static final int X0 = X - 210, X1 = X + 240, Z0 = Z - 64, Z1 = Z + 126, Y0 = BASE - 12, Y1 = BASE + 68;
		final int sx = X1 - X0 + 1, sz = Z1 - Z0 + 1, sy = Y1 - Y0 + 1;
		final BlockState[] states = new BlockState[sx * sz * sy];

		Voxels(SetPiece piece) {
			Land land = land(piece);
			for (int x = X0; x <= X1; x++) {
				for (int z = Z0; z <= Z1; z++) {
					BlockState[] column = Columns.one(land, x, z, MIN_Y, HEIGHT);
					for (int y = Y0; y <= Y1; y++) {
						states[index(x, y, z)] = column[y - MIN_Y];
					}
				}
			}
		}

		int index(int x, int y, int z) {
			return ((x - X0) * sz + (z - Z0)) * sy + (y - Y0);
		}

		boolean in(int x, int y, int z) {
			return x >= X0 && x <= X1 && z >= Z0 && z <= Z1 && y >= Y0 && y <= Y1;
		}

		BlockState at(int x, int y, int z) {
			return in(x, y, z) ? states[index(x, y, z)] : Blk.of("air");
		}

		/** The block at hall coordinates: east and south of its middle, up from its floor. */
		BlockState hall(int ix, int dy, int iz) {
			return at(X + ix, BASE + dy, Z + iz);
		}
	}

	private static final Map<BlockState, boolean[]> KINDS = new IdentityHashMap<>();

	/** Whether a body can be in the block, and whether it can stand on it. */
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

	private static boolean solid(Voxels v, int x, int y, int z) {
		return kind(v.at(x, y, z))[1];
	}

	private static boolean stand(Voxels v, int x, int y, int z) {
		return free(v, x, y, z) && free(v, x, y + 1, z) && (solid(v, x, y - 1, z) || !free(v, x, y - 1, z) && kind(v.at(x, y - 1, z))[1]);
	}

	/** Every cell a person can get to from a start, stepping up one block or down three. */
	private static boolean[] reach(Voxels v, int sx, int sy, int sz, int[] box) {
		boolean[] seen = new boolean[v.states.length];
		ArrayDeque<int[]> queue = new ArrayDeque<>();
		queue.add(new int[] {sx, sy, sz});
		seen[v.index(sx, sy, sz)] = true;
		int[][] steps = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
		while (!queue.isEmpty()) {
			int[] at = queue.poll();
			for (int[] s : steps) {
				int nx = at[0] + s[0], nz = at[2] + s[1];
				if (box != null && (nx < box[0] || nx > box[1] || nz < box[2] || nz > box[3])) {
					continue;
				}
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

	private static Voxels voxels;

	private static synchronized Voxels voxels() {
		if (voxels == null) {
			voxels = new Voxels(hall());
		}
		return voxels;
	}

	@Test
	void theHallIsAboutFourHundredByOneTwentyAndSixtyHigh() {
		SetPiece hall = hall();
		Box main = hall.shapes().getFirst().plan();
		assertTrue(Math.abs(main.sizeX() - 400) <= 2, "400 long: " + main.sizeX());
		assertTrue(Math.abs(main.sizeZ() - 120) <= 2, "120 wide: " + main.sizeZ());
		assertTrue(hall.bounds().minY() >= MIN_Y && hall.bounds().maxY() < MIN_Y + HEIGHT, "it fits in a copy's height");
		Voxels v = voxels();
		int top = 0;
		for (int dy = 0; dy < 70; dy++) {
			if (!v.hall(0, dy, 0).isAir()) {
				top = dy;
			}
		}
		assertTrue(top >= 59 && top <= 62, "the roof's ridge is 60 up: " + top);
		assertEquals(MeadHall.roofY(0), 60);
		assertTrue(MeadHall.roofY(-60) >= 46, "and its eaves stand high enough to walk under the galleries");
		assertEquals(Blk.of("copper_block"), v.hall(-35, MeadHall.roofY(-9), -9), "the roof is the shields");
	}

	@Test
	void everyZoneTheTrialsAskForIsThere() {
		SetPiece hall = hall();
		for (String name : List.of("subject", "thin", "post", "door", "podium", "leap_edge", "leap_pool", "wolf", "raven", "pair", "table", "bowl", "well", "rune_1", "rune_2",
			"rune_3", "rune_4", "rune_5", "rune_6")) {
			BlockPos at = hall.zone(name);
			assertNotNull(at, name);
			assertTrue(hall.bounds().covers(at.getX(), at.getZ()), name + " is inside the piece");
		}
	}

	@Test
	void theZonesStandWhereTheyShould() {
		SetPiece hall = hall();
		Voxels v = voxels();
		for (String name : List.of("subject", "thin", "post", "door", "leap_edge", "wolf", "pair", "rune_1", "rune_2", "rune_3", "rune_4", "rune_5", "rune_6")) {
			BlockPos at = hall.zone(name);
			assertTrue(stand(v, at.getX(), at.getY(), at.getZ()), name + " is a floor to stand on with room above: " + v.at(at.getX(), at.getY() - 1, at.getZ()));
		}
		BlockPos podium = hall.zone("podium");
		assertTrue(v.at(podium.getX(), podium.getY(), podium.getZ()).isAir(), "the podium's own block is free");
		assertTrue(solid(v, podium.getX(), podium.getY() - 1, podium.getZ()), "and stands on something solid");
		for (int dy = 1; dy <= 3; dy++) {
			assertTrue(v.at(podium.getX(), podium.getY() + dy, podium.getZ()).isAir(), "with room above for the hammer");
		}
		for (int dx = -2; dx <= 2; dx++) {
			for (int dz = -2; dz <= 2; dz++) {
				if (dx != 0 || dz != 0) {
					assertTrue(v.at(podium.getX() + dx, podium.getY(), podium.getZ() + dz).isAir(), "and round it");
				}
			}
		}
		BlockPos raven = hall.zone("raven");
		assertTrue(v.at(raven.getX(), raven.getY() - 1, raven.getZ()).getBlock() != Blk.of("air").getBlock(), "the raven's post is under it");
		assertTrue(v.at(raven.getX(), raven.getY(), raven.getZ()).isAir());
		// The things that are clicked are blocks.
		BlockPos table = hall.zone("table"), bowl = hall.zone("bowl"), well = hall.zone("well");
		assertTrue(v.at(table.getX(), table.getY(), table.getZ()).getBlock().getDescriptionId().contains("slab"), "the purse sits on a bench");
		assertTrue(v.at(table.getX(), table.getY() + 1, table.getZ()).isAir(), "with nobody on it");
		assertEquals(Blk.of("cauldron"), v.at(bowl.getX(), bowl.getY(), bowl.getZ()), "the bowl");
		assertTrue(solid(v, well.getX(), well.getY(), well.getZ()), "the rim of the well");
		assertEquals(Blk.of("water"), v.at(well.getX(), well.getY() - 4, well.getZ() - 2), "with water down in it");
	}

	@Test
	void theLeapEdgeIsFortyOrMoreOverADeepPool() {
		SetPiece hall = hall();
		Voxels v = voxels();
		BlockPos edge = hall.zone("leap_edge"), pool = hall.zone("leap_pool");
		assertTrue(edge.getY() - pool.getY() >= 40, "over 40 blocks: " + (edge.getY() - pool.getY()));
		for (int dx = -3; dx <= 3; dx++) {
			for (int dz = -3; dz <= 3; dz++) {
				for (int dy = 0; dy < 5; dy++) {
					if (dx == 0 && Math.abs(dz) == 3) {
						continue;
					}
					assertEquals(Blk.of("water"), v.at(pool.getX() + dx, pool.getY() - dy, pool.getZ() + dz), "water at least 4 deep, 7 by 7");
				}
			}
		}
		assertFalse(v.at(pool.getX() + 4, pool.getY(), pool.getZ()).getBlock() == Blk.of("water").getBlock(), "and no more than that wide");
		// Nothing between the edge and the pool: the fall goes down through open air.
		for (int y = pool.getY() + 1; y < edge.getY(); y++) {
			assertTrue(v.at(pool.getX(), y, pool.getZ()).isAir() || v.at(pool.getX(), y, pool.getZ()).getBlock() == Blk.of("ladder[facing=south]").getBlock(),
				"open air over the pool at " + y);
		}
		assertTrue(v.at(edge.getX(), edge.getY(), edge.getZ()).isAir(), "no rail where the ledge is open");
		assertFalse(v.at(edge.getX() + 3, edge.getY(), edge.getZ()).isAir(), "the gap in the rail is narrow");
	}

	@Test
	void everyPlaceInTheHallCanBeWalkedTo() {
		SetPiece hall = hall();
		Voxels v = voxels();
		boolean[] seen = reach(v, X + 212, BASE + 1, Z + 0, null);
		for (String name : List.of("subject", "thin", "post", "door", "leap_edge", "wolf", "raven", "pair", "table", "bowl", "well", "podium", "rune_1", "rune_2", "rune_3",
			"rune_4", "rune_5", "rune_6")) {
			BlockPos at = hall.zone(name);
			assertTrue(near(v, seen, at.getX(), at.getY(), at.getZ(), 2), name + " can be walked to");
		}
		// A step on each gallery, each side, along its length.
		for (int ix : new int[] {-190, -150, -97, -30, 0, 60, 100, 158}) {
			for (int iz : new int[] {-50, 49}) {
				assertTrue(near(v, seen, X + ix, BASE + MeadHall.L1 + 1, Z + iz, 1), "first gallery at " + ix + " " + iz);
				assertTrue(near(v, seen, X + ix, BASE + MeadHall.L2 + 1, Z + iz, 1), "second gallery at " + ix + " " + iz);
			}
		}
		for (int ix : new int[] {-150, -90, -40, 0, 40, 100, 150, 180}) {
			for (int iz : new int[] {-20, 0, 25}) {
				assertTrue(near(v, seen, X + ix, BASE + 1, Z + iz, 1), "the floor at " + ix + " " + iz);
			}
		}
	}

	@Test
	void aStairReachesEachGalleryFromTheFloorWithoutHelp() {
		Voxels v = voxels();
		for (int a : MeadHall.TOWERS) {
			for (int side : new int[] {-1, 1}) {
				// The wall side of a gallery is 1 in from the wall: z -56 or 55.
				int iz = side < 0 ? -56 : 55;
				int sign = side;
				int[] box = {X + a - 8, X + a + 26, Z + Math.min(iz, side < 0 ? -57 : 42), Z + Math.max(iz, side < 0 ? -43 : 56)};
				boolean[] seen = reach(v, X + a - 1, BASE + 1, Z + iz, box);
				int mid = side < 0 ? -48 : 49;
				assertTrue(near(v, seen, X + a + 24, BASE + MeadHall.L1 + 1, Z + mid, 1), "tower " + a + " " + sign + " reaches the first gallery");
				assertTrue(near(v, seen, X + a - 6, BASE + MeadHall.L2 + 1, Z + mid, 1), "tower " + a + " " + sign + " reaches the second gallery");
			}
		}
	}

	@Test
	void everyStepOfAStairIsAHalfBlockOrLess() {
		Voxels v = voxels();
		for (int a : MeadHall.TOWERS) {
			for (int k = 1; k <= 16; k++) {
				BlockState step = v.hall(a + k, k, -56);
				assertTrue(step.getBlock().getDescriptionId().contains("stairs"), "going up at " + (a + k) + ": " + step);
			}
			for (int j = 1; j <= 22; j++) {
				BlockState step = v.hall(a + 19 - j, MeadHall.L1 + j, -53);
				assertTrue(step.getBlock().getDescriptionId().contains("stairs"), "going on up at " + (a + 19 - j) + ": " + step);
			}
		}
	}

	@Test
	void thereAreWrongDoorsAndTheNorthWallHasOneBayMore() {
		Voxels v = voxels();
		List<Integer> north = new ArrayList<>(), south = new ArrayList<>();
		for (int ix = -99; ix <= 160; ix++) {
			if (v.hall(ix, 1, -59).getBlock().getDescriptionId().contains("door")) {
				north.add(ix);
			}
			if (v.hall(ix, 1, 58).getBlock().getDescriptionId().contains("door")) {
				south.add(ix);
			}
		}
		assertEquals(28, north.size(), "fourteen double doors on the north");
		assertEquals(26, south.size(), "and thirteen on the south");
		for (int ix : north) {
			assertFalse(south.contains(ix), "no door faces another at " + ix);
		}
		assertTrue(MeadHall.doorOffset(0, true) != MeadHall.doorOffset(0, false));
	}

	@Test
	void theHallIsLitWhereYouWalk() {
		Voxels v = voxels();
		int dark = 0, cells = 0;
		StringBuilder darkSpots = new StringBuilder();
		for (int ix = -190; ix <= 190; ix += 3) {
			for (int iz = -55; iz <= 54; iz += 3) {
				if (!stand(v, X + ix, BASE + 1, Z + iz)) {
					continue;
				}
				cells++;
				boolean lit = false;
				for (int dx = -7; dx <= 7 && !lit; dx++) {
					for (int dz = -7; dz <= 7 && !lit; dz++) {
						for (int dy = 0; dy <= 8 && !lit; dy++) {
							lit = v.hall(ix + dx, 1 + dy, iz + dz).getLightEmission() >= 10;
						}
					}
				}
				if (!lit) {
					dark++;
					if (darkSpots.length() < 400) {
						darkSpots.append('(').append(ix).append(',').append(iz).append(')');
					}
				}
			}
		}
		assertTrue(cells > 500, "a lot of floor: " + cells);
		assertTrue(dark * 20 < cells, "nearly all the floor has a light within seven blocks: " + dark + " of " + cells + " " + darkSpots);
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		SetPiece first = hall(), again = hall();
		assertEquals(MeadHall.hall(5L, BASE, PALETTE).x, MeadHall.hall(5L, BASE, PALETTE).x);
		double far = Math.hypot(MeadHall.hall(5L, BASE, PALETTE).x, MeadHall.hall(5L, BASE, PALETTE).z);
		assertTrue(far >= 499 && far <= 901, "500 to 900 out: " + far);
		assertNotEquals(MeadHall.hall(5L, BASE, PALETTE).x + "," + MeadHall.hall(5L, BASE, PALETTE).z,
			MeadHall.hall(6L, BASE, PALETTE).x + "," + MeadHall.hall(6L, BASE, PALETTE).z, "another world has it elsewhere");
		List<int[]> spots = new ArrayList<>();
		Random random = new Random(11);
		for (int i = 0; i < 2500; i++) {
			spots.add(new int[] {X + random.nextInt(520) - 230, Z + random.nextInt(260) - 70});
		}
		for (int lx = 0; lx < 16; lx++) {
			for (int lz = 0; lz < 16; lz++) {
				spots.add(new int[] {X - 180 + lx, Z - 8 + lz});
				spots.add(new int[] {X + 195 + lx, Z - 20 + lz});
			}
		}
		Land one = land(first), other = land(again);
		Map<Long, BlockState[]> forward = new HashMap<>();
		for (int[] spot : spots) {
			forward.put(BlockPos.asLong(spot[0], 0, spot[1]), Columns.one(one, spot[0], spot[1], MIN_Y, HEIGHT));
		}
		Collections.shuffle(spots, new Random(3));
		for (int[] spot : spots) {
			assertArrayEquals(forward.get(BlockPos.asLong(spot[0], 0, spot[1])), Columns.one(other, spot[0], spot[1], MIN_Y, HEIGHT), "column " + spot[0] + " " + spot[1]);
		}
	}

	@Test
	void theGroundIsLevelUnderItAndBlendsBackOverTheApron() {
		SetPiece hall = hall();
		assertEquals(BASE, hall.surface(X, Z, 90));
		assertEquals(BASE, hall.surface(X + 215, Z, 90), "in the forecourt");
		assertEquals(BASE, hall.surface(X + YARD_CHECK, Z + 100, 90), "in the yard");
		assertEquals(90, hall.surface(X + 600, Z, 90), "off the apron it is the land's own");
		assertTrue(hall.covers(X + 215, Z) && hall.covers(X + 115, Z + 118));
	}

	private static final int YARD_CHECK = 100;

	/** Pictures of the hall for looking at, written only when HALL_RENDER names a folder. */
	@Test
	void picturesForTheEye() throws Exception {
		String folder = System.getenv("HALL_RENDER");
		org.junit.jupiter.api.Assumptions.assumeTrue(folder != null && !folder.isBlank());
		Voxels v = voxels();
		java.nio.file.Files.createDirectories(java.nio.file.Path.of(folder));
		// Top down: the highest block's colour, shaded by height.
		java.awt.image.BufferedImage top = new java.awt.image.BufferedImage(v.sx * 2, v.sz * 2, java.awt.image.BufferedImage.TYPE_INT_RGB);
		for (int x = 0; x < v.sx; x++) {
			for (int z = 0; z < v.sz; z++) {
				int y = Voxels.Y1;
				while (y > Voxels.Y0 && kind(v.states[v.index(Voxels.X0 + x, y, Voxels.Z0 + z)])[0] && !v.states[v.index(Voxels.X0 + x, y, Voxels.Z0 + z)].getFluidState().isEmpty() == false) {
					y--;
				}
				while (y > Voxels.Y0 && v.states[v.index(Voxels.X0 + x, y, Voxels.Z0 + z)].isAir()) {
					y--;
				}
				int rgb = color(v.states[v.index(Voxels.X0 + x, y, Voxels.Z0 + z)], y - BASE);
				for (int a = 0; a < 2; a++) {
					for (int b = 0; b < 2; b++) {
						top.setRGB(x * 2 + a, z * 2 + b, rgb);
					}
				}
			}
		}
		javax.imageio.ImageIO.write(top, "png", new java.io.File(folder, "top.png"));
		// Slices: along the hall at the given rows, across it at the given columns.
		for (int iz : new int[] {0, -30, -50, 90}) {
			java.awt.image.BufferedImage img = new java.awt.image.BufferedImage(v.sx * 2, v.sy * 4, java.awt.image.BufferedImage.TYPE_INT_RGB);
			for (int x = 0; x < v.sx; x++) {
				for (int y = 0; y < v.sy; y++) {
					int rgb = color(v.states[v.index(Voxels.X0 + x, Voxels.Y0 + y, Z + iz)], y - 12);
					for (int a = 0; a < 2; a++) {
						for (int b = 0; b < 4; b++) {
							img.setRGB(x * 2 + a, (v.sy - 1 - y) * 4 + b, rgb);
						}
					}
				}
			}
			javax.imageio.ImageIO.write(img, "png", new java.io.File(folder, "along_" + iz + ".png"));
		}
		for (int ix : new int[] {0, 64, 100, -174, 181, 201}) {
			java.awt.image.BufferedImage img = new java.awt.image.BufferedImage(v.sz * 3, v.sy * 3, java.awt.image.BufferedImage.TYPE_INT_RGB);
			for (int z = 0; z < v.sz; z++) {
				for (int y = 0; y < v.sy; y++) {
					int rgb = color(v.states[v.index(X + ix, Voxels.Y0 + y, Voxels.Z0 + z)], y - 12);
					for (int a = 0; a < 3; a++) {
						for (int b = 0; b < 3; b++) {
							img.setRGB(z * 3 + a, (v.sy - 1 - y) * 3 + b, rgb);
						}
					}
				}
			}
			javax.imageio.ImageIO.write(img, "png", new java.io.File(folder, "across_" + ix + ".png"));
		}
	}

	private static int color(BlockState state, int dy) {
		if (state.isAir()) {
			return 0xA8C8E8;
		}
		int c = state.getMapColor(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).col;
		double shade = state.getLightEmission() > 5 ? 1.5 : 0.65 + Math.max(0, Math.min(0.45, (dy + 10) / 120.0));
		int r = Math.min(255, (int) (((c >> 16) & 255) * shade)), g = Math.min(255, (int) (((c >> 8) & 255) * shade)), b = Math.min(255, (int) ((c & 255) * shade));
		return r << 16 | g << 8 | b;
	}
}

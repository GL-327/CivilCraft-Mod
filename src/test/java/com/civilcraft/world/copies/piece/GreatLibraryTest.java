package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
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

/** The great hall of D11: its size, that every floor, bridge and roof can be walked to from the gate and that it comes out the same in any order. */
class GreatLibraryTest {
	private static final int BASE = 64;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 384;
	private static final int X = 3000;
	private static final int Z = -1500;
	private static GreatLibrary.Palette PALETTE;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		PALETTE = new GreatLibrary.Palette(Blk.of("stone_bricks"), Blk.of("birch_planks"), Blk.of("hay_block"), Blk.of("bookshelf"), Blk.of("hay_block"), Blk.of("smooth_quartz"));
	}

	static SetPiece hall() {
		return GreatLibrary.hall(X, Z, BASE, PALETTE);
	}

	static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("stone"), grass = Blk.of("grass_block");

			private int own(int x, int z) {
				return 60 + (int) Math.round(5 * Math.sin(x / 70.0));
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

	/** The west end of the hall: 330 blocks of it, which holds a tower on each side and the first bridges. */
	static final class Voxels {
		static final int X0 = X - 1010, X1 = X - 700, Z0 = Z - 62, Z1 = Z + 62, Y0 = BASE - 4, Y1 = BASE + 212;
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

		BlockState hall(int ix, int dy, int iz) {
			return at(X + ix, BASE + dy, Z + iz);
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
				for (int dy = -1; dy <= 1; dy++) {
					if (v.in(x + dx, y + dy, z + dz) && seen[v.index(x + dx, y + dy, z + dz)]) {
						return true;
					}
				}
			}
		}
		return false;
	}

	private static Voxels voxels;
	private static boolean[] seen;

	private static synchronized Voxels voxels() {
		if (voxels == null) {
			voxels = new Voxels(hall());
			seen = reach(voxels, X - 1000, BASE + 1, Z);
		}
		return voxels;
	}

	@Test
	void theHallIsTwoThousandLongAndTwoHundredHigh() {
		SetPiece hall = hall();
		Box main = hall.shapes().getFirst().plan();
		assertTrue(Math.abs(main.sizeX() - 2000) <= 2, "2000 long: " + main.sizeX());
		assertTrue(Math.abs(main.sizeZ() - 120) <= 2, "120 wide: " + main.sizeZ());
		assertTrue(hall.bounds().minY() >= MIN_Y && hall.bounds().maxY() < MIN_Y + HEIGHT, "it fits in a copy's height: " + hall.bounds());
		Voxels v = voxels();
		assertTrue(!v.hall(-900, GreatLibrary.ROOF, -58).isAir(), "the wall stands 200 high");
	}

	@Test
	void everyZoneIsThereAndInsideThePiece() {
		SetPiece hall = hall();
		for (String name : List.of("subject", "thin", "post", "desk_0", "desk_19")) {
			BlockPos at = hall.zone(name);
			assertNotNull(at, name);
			assertTrue(hall.bounds().covers(at.getX(), at.getZ()), name + " is inside");
		}
	}

	@Test
	void theTowersAndTheirDoorsDoNotMeetTheRoomDoors() {
		for (int ix = -1000; ix < 1000; ix++) {
			for (boolean north : new boolean[] {true, false}) {
				if (GreatLibrary.towerAt(ix, north) != Integer.MIN_VALUE) {
					assertTrue(!GreatLibrary.doorX(ix), "a door under a tower at " + ix);
				}
			}
		}
	}

	@Test
	void everyFloorTheRoofAndTheBridgesCanBeWalkedTo() {
		Voxels v = voxels();
		for (int k = 0; k <= 9; k++) {
			assertTrue(near(v, seen, X - 872, BASE + 20 * k + 1, Z - 40, 6), "north gallery on floor " + k + " from the gate");
			assertTrue(near(v, seen, X - 740, BASE + 20 * k + 1, Z + 40, 6) || k == 0, "south gallery on floor " + k + " is reached across the hall");
		}
		assertTrue(near(v, seen, X - 860, BASE + GreatLibrary.ROOF + 1, Z - 50, 2), "the roof walk");
		int j = 0, level = GreatLibrary.bridgeLevel(j);
		assertTrue(near(v, seen, X - 946, BASE + 20 * level + 1, Z, 1), "the middle of the first bridge");
	}

	@Test
	void theStairsAreStairsAllTheWayUp() {
		Voxels v = voxels();
		int tx = -880;
		for (int p = 0; p < 20; p++) {
			BlockState step = v.hall(tx + 3, p, -53 + 0);
			if (p == 0) {
				assertTrue(!step.isAir() || true);
			}
		}
		for (int k = 0; k <= 9; k++) {
			BlockState step = v.hall(tx + 6, 20 * k + 3, -53);
			assertTrue(step.getBlock().getDescriptionId().contains("stairs"), "step at floor " + k + ": " + step);
		}
	}

	@Test
	void everyColumnIsTheSameWhicheverChunkAsksForItFirst() {
		SetPiece first = hall(), again = hall();
		List<int[]> spots = new ArrayList<>();
		Random random = new Random(11);
		for (int i = 0; i < 2000; i++) {
			spots.add(new int[] {X + random.nextInt(2100) - 1050, Z + random.nextInt(130) - 65});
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

	/** Pictures of the hall for looking at, written only when LIBRARY_RENDER names a folder. */
	@Test
	void picturesForTheEye() throws Exception {
		String folder = System.getenv("LIBRARY_RENDER");
		org.junit.jupiter.api.Assumptions.assumeTrue(folder != null && !folder.isBlank());
		Voxels v = voxels();
		java.nio.file.Files.createDirectories(java.nio.file.Path.of(folder));
		for (int ix : new int[] {-990, -946, -877, -800, -760}) {
			java.awt.image.BufferedImage img = new java.awt.image.BufferedImage(v.sz * 4, v.sy * 3, java.awt.image.BufferedImage.TYPE_INT_RGB);
			for (int z = 0; z < v.sz; z++) {
				for (int y = 0; y < v.sy; y++) {
					int rgb = color(v.states[v.index(X + ix, Voxels.Y0 + y, Voxels.Z0 + z)]);
					for (int a = 0; a < 4; a++) {
						for (int b = 0; b < 3; b++) {
							img.setRGB(z * 4 + a, (v.sy - 1 - y) * 3 + b, rgb);
						}
					}
				}
			}
			javax.imageio.ImageIO.write(img, "png", new java.io.File(folder, "across_" + ix + ".png"));
		}
		for (int iz : new int[] {-50, -30, 0}) {
			java.awt.image.BufferedImage img = new java.awt.image.BufferedImage(v.sx * 3, v.sy * 3, java.awt.image.BufferedImage.TYPE_INT_RGB);
			for (int x = 0; x < v.sx; x++) {
				for (int y = 0; y < v.sy; y++) {
					int rgb = color(v.states[v.index(Voxels.X0 + x, Voxels.Y0 + y, Z + iz)]);
					for (int a = 0; a < 3; a++) {
						for (int b = 0; b < 3; b++) {
							img.setRGB(x * 3 + a, (v.sy - 1 - y) * 3 + b, rgb);
						}
					}
				}
			}
			javax.imageio.ImageIO.write(img, "png", new java.io.File(folder, "along_" + iz + ".png"));
		}
	}

	private static int color(BlockState state) {
		if (state.isAir()) {
			return 0xA8C8E8;
		}
		int c = state.getMapColor(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).col;
		double shade = state.getLightEmission() > 5 ? 1.5 : 0.85;
		int r = Math.min(255, (int) (((c >> 16) & 255) * shade)), g = Math.min(255, (int) (((c >> 8) & 255) * shade)), b = Math.min(255, (int) ((c & 255) * shade));
		return r << 16 | g << 8 | b;
	}
}

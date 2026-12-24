package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Column;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** Set pieces: their bounds, the ground under them, the Colosseum's arena column by column and the budget for what moves. */
class SetPieceTest {
	private static final int BASE = 70;
	private static final int MIN_Y = -64;
	private static final int HEIGHT = 384;

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
	}

	/** Rolling ground with a piece on it, the way a copy's land carries one. */
	private static Land land(SetPiece piece) {
		return new Land(1) {
			private final BlockState stone = Blk.of("stone"), grass = Blk.of("grass_block");

			private int own(int x, int z) {
				return 64 + (int) Math.round(12 * Math.sin(x / 90.0) + 9 * Math.cos(z / 70.0));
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

	@Test
	void theArenaIsAsBigAsTheDesignAndFitsTheWorld() {
		SetPiece arena = Colosseum.arena(0, 0, BASE);
		Box box = arena.bounds();
		assertTrue(Math.abs(box.sizeX() - 1150) <= 2, "1,150 long: " + box.sizeX());
		assertTrue(Math.abs(box.sizeZ() - 950) <= 2, "950 wide: " + box.sizeZ());
		assertEquals(BASE + Colosseum.TOP + Colosseum.MAST, box.maxY(), "the masts are the top of it");
		assertEquals(BASE - Colosseum.LEVEL * Colosseum.LEVELS - 2, box.minY(), "the undercroft is the bottom");
		assertTrue(box.minY() > MIN_Y && box.maxY() < MIN_Y + HEIGHT, "it fits in a copy of today's height");
		assertEquals(box.grow(64), arena.outer());
		assertTrue(arena.covers(0, 0) && arena.covers(620, 0) && arena.covers(0, 520));
		assertFalse(arena.covers(700, 0) || arena.covers(0, 600));
		Ring ring = new Ring(0, 0, Colosseum.A, Colosseum.B, Colosseum.SAND_A, Colosseum.SAND_B);
		double a = Colosseum.A, b = Colosseum.B, ramanujan = Math.PI * (3 * (a + b) - Math.sqrt((3 * a + b) * (a + 3 * b)));
		assertEquals(ramanujan, ring.perimeter(), 2, "the way round");
		for (String zone : List.of("subject", "thin", "post", "box", "sand")) {
			BlockPos at = arena.zone(zone);
			assertNotNull(at, zone);
			assertTrue(box.covers(at.getX(), at.getZ()) && at.getY() >= box.minY() && at.getY() <= box.maxY(), zone + " is inside it");
		}
		assertNull(arena.zone("nowhere"));
	}

	@Test
	void theGroundIsLevelUnderItAndBlendsBackOverTheApron() {
		SetPiece arena = Colosseum.arena(0, 0, BASE);
		assertEquals(BASE, arena.surface(0, 0, 40));
		assertEquals(BASE, arena.surface(560, 0, 99), "on the outer wall");
		assertEquals(99, arena.surface(700, 0, 99), "off the apron the land's own");
		int last = BASE;
		for (int x = 576; x <= 640; x++) {
			int y = arena.surface(x, 0, 99);
			assertTrue(y >= last && y <= 99, "it climbs back to the land's height without a step down at " + x);
			last = y;
		}
		Land land = land(arena);
		for (int x : new int[] {0, 300, 560, 590, 610, 639, 700}) {
			BlockState[] column = Columns.one(land, x, 37, MIN_Y, HEIGHT);
			int ground = land.surface(x, 37);
			if (x >= 590) {
				assertFalse(column[ground - MIN_Y].isAir(), "the ground is where surface says at " + x);
				assertTrue(column[ground + 1 - MIN_Y].isAir(), "and open above it at " + x);
			}
		}
	}

	@Test
	void everyColumnOfTheArenaIsTheSameWhicheverChunkAsksForItFirst() {
		long seed = 812_334_551L;
		SetPiece first = Colosseum.arena(seed, BASE), again = Colosseum.arena(seed, BASE);
		assertEquals(first.x, again.x);
		assertEquals(first.z, again.z);
		assertNotEquals(first.x + "," + first.z, Colosseum.arena(seed + 1, BASE).x + "," + Colosseum.arena(seed + 1, BASE).z, "another world has it elsewhere");
		double far = Math.hypot(first.x, first.z);
		assertTrue(far >= 899 && far <= 1301, "900 to 1,300 out: " + far);
		List<int[]> spots = new ArrayList<>();
		Random random = new Random(5);
		for (int i = 0; i < 1500; i++) {
			spots.add(new int[] {first.x + random.nextInt(1300) - 650, first.z + random.nextInt(1100) - 550});
		}
		// Whole chunks across the outer wall, the seats, the podium and the sand.
		for (int cx = 0; cx < 4; cx++) {
			for (int lx = 0; lx < 16; lx++) {
				for (int lz = 0; lz < 16; lz++) {
					spots.add(new int[] {first.x + 260 + cx * 80 + lx, first.z + lz});
				}
			}
		}
		Land one = land(first), other = land(again);
		Map<Long, BlockState[]> forward = new HashMap<>();
		for (int[] spot : spots) {
			forward.put(BlockPos.asLong(spot[0], 0, spot[1]), Columns.one(one, spot[0], spot[1], MIN_Y, HEIGHT));
		}
		Collections.shuffle(spots, new Random(9));
		for (int[] spot : spots) {
			BlockState[] made = Columns.one(other, spot[0], spot[1], MIN_Y, HEIGHT);
			assertArrayEquals(forward.get(BlockPos.asLong(spot[0], 0, spot[1])), made, "column " + spot[0] + " " + spot[1]);
			assertArrayEquals(made, Columns.one(one, spot[0], spot[1], MIN_Y, HEIGHT), "column " + spot[0] + " " + spot[1] + " asked again");
		}
	}

	@Test
	void theArenaHasArchesSeatsSandAndAnUndercroft() {
		SetPiece arena = Colosseum.arena(0, 0, BASE);
		Land land = land(arena);
		Shape bowl = arena.shapes().getFirst();
		// Find a column in the outer wall at the middle of an arch, and one on a pier.
		At arch = null, pier = null;
		for (int x = 20; x < 300 && (arch == null || pier == null); x++) {
			int z = (int) Math.round(Colosseum.B * Math.sqrt(1 - x * x / (double) (Colosseum.A * Colosseum.A))) - 4;
			At at = bowl.where(x, z);
			if (at == null || at.v < 2 || at.v >= 5) {
				continue;
			}
			if (arch == null && at.fromBayMiddle() < 2) {
				arch = at;
			}
			if (pier == null && at.fromBayEnd() < 2) {
				pier = at;
			}
		}
		assertNotNull(arch);
		assertNotNull(pier);
		assertEquals(arch.length / Colosseum.ARCHES, arch.bayLength, 1e-6);
		BlockState[] open = Columns.one(land, arch.x, arch.z, MIN_Y, HEIGHT), solid = Columns.one(land, pier.x, pier.z, MIN_Y, HEIGHT);
		assertTrue(open[BASE + 20 - MIN_Y].isAir(), "the first storey's arch is open");
		assertTrue(open[BASE + Colosseum.FLOOR2 + 20 - MIN_Y].isAir(), "and the second's");
		assertFalse(solid[BASE + 20 - MIN_Y].isAir(), "the pier between is stone");
		assertFalse(open[BASE + Colosseum.TOP - MIN_Y].isAir(), "the attic is solid at the top");
		assertTrue(Colosseum.seatHeight(0) == Colosseum.PODIUM && Colosseum.seatHeight(20) == Colosseum.PODIUM + 10, "rows two deep and one high");
		assertEquals(Colosseum.PODIUM + 25, Colosseum.seatHeight(52), "a walk after 25 rows");
		assertEquals(Colosseum.PODIUM + 28, Colosseum.seatHeight(54), "and a step up past it");
		int last = 0;
		for (double out = 0; out < 280; out += 0.5) {
			assertTrue(Colosseum.seatHeight(out) >= last && Colosseum.seatHeight(out) <= Colosseum.ROOF, "the seats only climb");
			last = Colosseum.seatHeight(out);
		}
		BlockState[] sand = Columns.one(land, 130, 40, MIN_Y, HEIGHT);
		assertFalse(sand[BASE - MIN_Y].isAir(), "the sand");
		assertTrue(sand[BASE + 1 - MIN_Y].isAir() && sand[BASE + 100 - MIN_Y].isAir(), "open to the sky over the thin point");
		BlockPos post = arena.zone("post");
		BlockState[] cell = Columns.one(land, post.getX(), post.getZ(), MIN_Y, HEIGHT);
		assertTrue(cell[post.getY() - MIN_Y].isAir() && cell[post.getY() + 1 - MIN_Y].isAir(), "room to stand at the post in the undercroft");
		assertFalse(cell[post.getY() - 1 - MIN_Y].isAir(), "on a floor");
		assertFalse(cell[BASE - MIN_Y].isAir(), "under the sand");
	}

	@Test
	void ordinaryStructuresAndOresKeepOut() {
		List<SetPiece> pieces = List.of(Colosseum.arena(0, 0, BASE));
		assertTrue(SetPiece.anyMeets(pieces, 100, 100, 140, 140, 8));
		assertTrue(SetPiece.anyMeets(pieces, 640, 0, 700, 40, 8), "the apron and a margin are kept clear too");
		assertFalse(SetPiece.anyMeets(pieces, 760, 0, 800, 40, 8));
		assertTrue(SetPiece.anyCovers(pieces, 0, 0));
		assertFalse(SetPiece.anyCovers(pieces, 0, 900));
		assertThrows(IllegalArgumentException.class, () -> SetPiece.at("Too close", 0, 0, BASE).apron(10));
		assertThrows(IllegalArgumentException.class, () -> SetPiece.at("Nothing", 0, 0, BASE).build());
	}

	@Test
	void shapesPutAColumnWhereTheAuthorExpects() {
		Strip hull = Strip.hull(0, 0, 900, 0, 100, 120, 40);
		assertEquals(900, hull.length(), 1e-9);
		At midships = hull.where(450, 30);
		assertEquals(450, midships.u, 1e-9);
		assertEquals(100, midships.width, 1e-9);
		assertEquals(80, midships.v, 1e-9);
		assertNull(hull.where(890, 30), "the bow narrows to a point");
		assertNotNull(hull.where(890, 0));
		Rect pit = new Rect(0, 0, 3000, 400).cells(8, 8);
		At figure = pit.where(17, 3);
		assertEquals(Math.floorDiv(1500 + 17, 8), figure.cellX);
		assertEquals(Math.floorDiv(200 + 3, 8), figure.cellZ);
		assertEquals(197, figure.edge, 1e-9);
		At edge = Ring.whole(0, 0, 50, 50).where(49, 0);
		assertTrue(edge.v < 1.5, "the edge of a round tower");
	}

	@Test
	void whatMovesStaysInsideItsBudgetHoweverManyPeopleCome() {
		SetPiece arena = Colosseum.arena(0, 0, BASE);
		List<Vec3> one = List.of(new Vec3(31, BASE - 10, 23));
		List<Motion.Want> near = Motion.choose(List.of(arena), one);
		assertTrue(!near.isEmpty() && near.size() <= Motion.PER_PERSON, "one person sees the nearest lifts: " + near.size());
		for (Motion.Want want : near) {
			assertTrue(want.distance() <= Motion.RANGE);
			assertTrue(Colosseum.lift(want.spot().getX(), want.spot().getZ()), "a lift is where a shaft is");
		}
		List<Vec3> crowd = new ArrayList<>();
		for (int i = 0; i < 40; i++) {
			crowd.add(new Vec3(-250 + i * 13, BASE - 10, (i % 5 - 2) * 40));
		}
		List<Motion.Want> many = Motion.choose(List.of(arena), crowd);
		assertEquals(Motion.PER_WORLD, many.size(), "forty people still only get the world's share");
		assertEquals(many.size(), many.stream().map(Motion.Want::key).distinct().count(), "no spot twice");
		assertTrue(Motion.choose(List.of(arena), List.of(new Vec3(5000, 70, 5000))).isEmpty(), "nobody near, nothing shown");
		assertThrows(IllegalArgumentException.class, () -> SetPiece.at("Too busy", 0, 0, BASE).mover(Mover.at(Motion.MOST_ELEMENTS + 1, List.of(), (scene, spot) -> {
		})));
	}
}

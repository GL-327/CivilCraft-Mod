package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import com.civilcraft.world.copies.Blk;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.structure.StructureSpec;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.CakeBlock;
import net.minecraft.world.level.block.CandleBlock;
import net.minecraft.world.level.block.LadderBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.SupportType;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The land of F12 as a visitor finds it: the doorway on level sand, a hollow to walk through under the big dune, its top, the nests and both ends of the flight. */
class FlightLandTest {
	private static final int MIN_Y = -64, HEIGHT = 384;

	@BeforeAll
	static void boot() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
	}

	@AfterAll
	static void clear() {
		TestItems.reset();
	}

	static FlightLand land() {
		String[] ore = {"iron_ore", "lapis_ore", "copper_ore", "gold_ore"};
		return new FlightLand(20261223L, 0, FlightLand.AHEAD, new FlightLand.Palette(Blk.of("white_concrete_powder"), Blk.of("white_concrete"), Blk.of("black_concrete_powder"), Blk.of("cyan_concrete_powder"), Blk.of("gray_concrete_powder"),
			Blk.of("light_gray_concrete_powder"), name -> Blk.of("sandstone_slab[type=bottom]"), Blk.of("structure_void"), Blk.of("structure_void"), rank -> Blk.of(ore[rank]), MachineTest.palette()));
	}

	/** The highest solid block of a column. */
	private static int top(BlockState[] column) {
		for (int i = HEIGHT - 1; i >= 0; i--) {
			if (!column[i].isAir() && column[i].getFluidState().isEmpty() && !column[i].is(Blk.of("structure_void").getBlock())) {
				return i + MIN_Y;
			}
		}
		return MIN_Y - 1;
	}

	@Test
	void theDoorwayStandsOnLevelSandAndEveryKindOfLandIsNear() {
		FlightLand land = land();
		for (int dx = -15; dx <= 15; dx++) {
			for (int dz = -4; dz <= 20; dz++) {
				assertEquals(FlightLand.BASE, land.surface(dx, FlightLand.AHEAD + dz), dx + " " + dz);
			}
		}
		Set<Integer> biomes = new HashSet<>();
		int high = 0;
		for (int x = -500; x <= 600; x += 7) {
			for (int z = -1900; z <= 850; z += 7) {
				biomes.add(land.biome(x, z));
				high = Math.max(high, land.surface(x, z));
			}
		}
		assertEquals(5, biomes.size());
		assertTrue(high >= FlightLand.BASE + 176 && high < FlightLand.BASE + 190, "the big dune is " + (high - FlightLand.BASE) + " high");
	}

	@Test
	void theGroundIsWhereItIsSaidToBe() {
		FlightLand land = land();
		Random random = new Random(4);
		List<String> wrong = new ArrayList<>();
		for (int i = 0; i < 6000; i++) {
			int x = random.nextInt(800) - 330, z = 700 - random.nextInt(2400), c = land.c(z), s = land.s(x);
			if (SetPiece.anyCovers(land.pieces(), x, z) || land.nests().stream().anyMatch(nest -> Math.abs(nest.getX() - x) < 9 && Math.abs(nest.getZ() - z) < 9) || land.dune.lip(c) - s > 0 && land.dune.lip(c) - s <= 20) {
				continue;
			}
			int is = top(Columns.one(land, x, z, MIN_Y, HEIGHT)), said = land.surface(x, z);
			// Foam lies on the sea.
			if (is != said && is != said + 1 && !(said < FlightLand.SEA && is == FlightLand.SEA)) {
				wrong.add(c + " " + s + " is " + is + " and not " + said);
			}
		}
		assertTrue(wrong.isEmpty(), wrong.size() + " places: " + wrong.subList(0, Math.min(8, wrong.size())));
	}

	@Test
	void everyPlaceStandsOnLevelSandAndClearOfTheOthers() {
		FlightLand land = land();
		List<FlightLand.Place> all = new ArrayList<>(FlightLand.PLACES);
		all.add(FlightLand.LAIR);
		List<int[]> taken = new ArrayList<>();
		for (FlightLand.Place place : all) {
			StructureSpec spec = StructureSpec.load(place.name());
			int x0 = land.x + place.s() - spec.sizeX() / 2, z0 = land.z - place.c() - spec.sizeZ() / 2, x1 = x0 + spec.sizeX() - 1, z1 = z0 + spec.sizeZ() - 1;
			assertTrue(Math.max(spec.sizeX(), spec.sizeZ()) / 2 <= place.half(), place + " is larger than was said");
			// One further than it reaches, since its height is worked out from there as well.
			for (int x = x0; x <= x1 + 1; x++) {
				for (int z = z0; z <= z1 + 1; z++) {
					int h = land.surface(x, z) - FlightLand.BASE;
					assertTrue(h >= -1 && h <= 1 && land.dune.top(land.c(z), land.s(x)) == 0, place + " has " + h + " under it at " + land.c(z) + " " + land.s(x));
				}
			}
			assertTrue(!SetPiece.anyMeets(land.pieces(), x0, z0, x1, z1, 1), place + " stands in a set piece");
			for (int[] other : taken) {
				assertTrue(x0 > other[2] + 6 || x1 < other[0] - 6 || z0 > other[3] + 6 || z1 < other[1] - 6, place + " stands in another");
			}
			taken.add(new int[] {x0, z0, x1, z1});
		}
	}

	@Test
	void somebodyCanWalkTheRailFromEndToEndUnderTheDune() {
		FlightLand land = land();
		for (int c = 90; c < FlightLand.RAIL_TO - 60; c++) {
			for (int s = -4; s <= 6; s++) {
				BlockState[] column = Columns.one(land, land.x + s, land.z - c, MIN_Y, HEIGHT);
				for (int h = 3; h < 14; h++) {
					BlockState state = column[FlightLand.BASE + h - MIN_Y];
					assertTrue(state.isAir() || state.is(Blk.of("structure_void").getBlock()), state + " over the rail at " + c + " " + h + " " + s);
				}
			}
		}
	}

	@Test
	void theDoorwayTheRingAndTheMachineAreJoined() {
		FlightLand land = land();
		Stride walk = new Stride(land, -45, 60, 45, 420, MIN_Y, HEIGHT);
		walk.drop = 90;
		assertTrue(walk.walk(new BlockPos(0, FlightLand.BASE + 1, FlightLand.AHEAD)));
		BlockPos thin = land.pieces().stream().map(piece -> piece.zone("thin")).filter(zone -> zone != null).findFirst().orElseThrow();
		assertTrue(walk.near(thin.offset(6, 0, 0), 2), "nobody gets to the edge of the ring");
		assertTrue(walk.near(land.landingBook(), 2), "nobody gets to the book at the landing");
	}

	@Test
	void theTopOfTheBigDuneCanBeWalkedUp() {
		FlightLand land = land();
		Stride walk = new Stride(land, -20, -620, 430, -60, MIN_Y, HEIGHT);
		walk.drop = 200;
		assertTrue(walk.walk(land.at(150, 1, -10)));
		assertTrue(walk.near(land.at(FlightDune.SUMMIT_C + 14, land.surface(FlightDune.SUMMIT_S, land.z - FlightDune.SUMMIT_C - 14) - FlightLand.BASE + 1, FlightDune.SUMMIT_S), 3), "nobody gets to the top of the big dune");
		assertEquals(List.of(), walk.lost().stream().map(BlockPos::toShortString).toList(), "places with no way back");
	}

	@Test
	void everyNestCanBeReachedFromAbove() {
		FlightLand land = land();
		List<String> missed = new ArrayList<>();
		assertTrue(land.nests().size() >= 24, land.nests().size() + " nests");
		for (FlightFaces.Face face : FlightFaces.ALL) {
			int x0 = land.x + face.s() - face.half() - 24, x1 = land.x + face.s() + face.half() + 24, z0 = land.z - face.c() - (int) (face.high() * 3.1) - 20, z1 = land.z - face.c() + 60;
			Stride walk = new Stride(land, x0, z0, x1, z1, MIN_Y, HEIGHT);
			walk.drop = 200;
			boolean stands = false;
			for (int i = 0; i < 60 && !stands; i++) {
				BlockPos start = new BlockPos(land.x + face.s() + (i % 5 - 2) * 9, 0, z0 + 8 + i * 2);
				int y = land.surface(start.getX(), start.getZ());
				stands = y >= FlightLand.BASE && (walk.walk(start.atY(y + 1)) || walk.walk(start.atY(y + 2)));
			}
			assertTrue(stands, "no ground behind " + face);
			for (BlockPos nest : land.nests()) {
				if (nest.getX() > x0 && nest.getX() < x1 && nest.getZ() > z0 && nest.getZ() < z1 && !walk.near(nest.above(), 3)) {
					missed.add(land.c(nest.getZ()) + " " + (nest.getY() - FlightLand.BASE) + " " + land.s(nest.getX()));
				}
			}
		}
		assertEquals(List.of(), missed, "nobody gets to these nests");
	}

	@Test
	void theRailRunsAThousandBlocksAndTheTowerCanBeClimbed() {
		FlightLand land = land();
		int rail = 0;
		for (int c = FlightLand.RAIL_FROM; c <= FlightLand.RAIL_TO; c++) {
			rail += Columns.one(land, land.x, land.z - c, MIN_Y, HEIGHT)[FlightLand.BASE + 2 - MIN_Y].is(Blk.of("polished_deepslate").getBlock()) ? 1 : 0;
		}
		assertTrue(rail >= 990, "the rail is " + rail + " long");
		Stride walk = new Stride(land, -40, -1010, 40, -900, MIN_Y, HEIGHT);
		walk.drop = 90;
		assertTrue(walk.walk(land.at(FlightCamps.TOWER - 30, 1, -14)));
		assertTrue(walk.near(land.at(FlightCamps.TOWER, 31, 1), 2), "nobody gets up the tower");
		assertTrue(walk.near(land.towerBook(), 2), "nobody gets to the book at the tower");
	}

	@Test
	void nothingThatWasBuiltHangsOnNothing() {
		FlightLand land = land();
		List<String> loose = new ArrayList<>();
		for (SetPiece piece : land.pieces()) {
			var box = piece.bounds();
			Map<Long, BlockState[]> columns = new HashMap<>();
			for (int x = box.minX() - 1; x <= box.maxX() + 1; x++) {
				for (int z = box.minZ() - 1; z <= box.maxZ() + 1; z++) {
					columns.put(ChunkPos.pack(x, z), Columns.one(land, x, z, MIN_Y, HEIGHT));
				}
			}
			columns.forEach((key, column) -> {
				for (int i = 1; i < HEIGHT - 1; i++) {
					BlockState state = column[i];
					boolean holds = true;
					if (state.getBlock() instanceof LadderBlock) {
						Direction out = state.getValue(LadderBlock.FACING);
						BlockState[] behind = columns.get(ChunkPos.pack(ChunkPos.getX(key) - out.getStepX(), ChunkPos.getZ(key) - out.getStepZ()));
						holds = behind == null || behind[i].isFaceSturdy(EmptyBlockGetter.INSTANCE, BlockPos.ZERO, out);
					} else if (state.getBlock() instanceof LanternBlock && state.getValue(LanternBlock.HANGING)) {
						holds = column[i + 1].isFaceSturdy(EmptyBlockGetter.INSTANCE, BlockPos.ZERO, Direction.DOWN, SupportType.CENTER);
					} else if (state.getBlock() instanceof LanternBlock || state.getBlock() instanceof CandleBlock || state.getBlock() instanceof CakeBlock) {
						holds = column[i - 1].isFaceSturdy(EmptyBlockGetter.INSTANCE, BlockPos.ZERO, Direction.UP, SupportType.CENTER);
					}
					if (!holds) {
						loose.add(land.c(ChunkPos.getZ(key)) + " " + (i + MIN_Y - FlightLand.BASE) + " " + land.s(ChunkPos.getX(key)) + " " + state);
					}
				}
			});
		}
		assertEquals(List.of(), loose);
	}
}

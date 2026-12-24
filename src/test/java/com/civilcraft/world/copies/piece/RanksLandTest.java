package com.civilcraft.world.copies.piece;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.civilcraft.items.TestItems;
import com.civilcraft.items.content.ItemContent;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.copies.Copy;
import com.civilcraft.world.copies.land.Columns;
import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.ClayArmyTest.Voxels;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The land of E11 as a visitor finds it: the doorway on level ground, the three pits, the mound and the ways between them. */
class RanksLandTest {
	private static final int MIN_Y = ClayArmyTest.MIN_Y, HEIGHT = ClayArmyTest.HEIGHT;
	private static final long SEED = 4242;
	private static Copy copy;
	private static Land land;
	private static BlockPos arrival;

	@BeforeAll
	static void load() {
		TestItems.bootstrap();
		TestItems.reset();
		ItemContent.registerAll();
		copy = Copies.byLabel("E11");
		assertNotNull(copy);
		land = copy.land(SEED, null);
		arrival = copy.arrivalHint();
	}

	@AfterAll
	static void clear() {
		TestItems.reset();
	}

	private static BlockPos zone(String name) {
		for (SetPiece piece : land.pieces()) {
			if (piece.zone(name) != null) {
				return piece.zone(name);
			}
		}
		throw new AssertionError(name);
	}

	@Test
	void theDoorwayStandsOnLevelGroundAndTheLandRisesAndFalls() {
		int base = land.surface(arrival.getX(), arrival.getZ());
		for (int dx = -14; dx <= 14; dx++) {
			for (int dz = -2; dz <= 15; dz++) {
				assertEquals(base, land.surface(arrival.getX() + dx, arrival.getZ() + dz), dx + " " + dz);
			}
		}
		int low = 999, high = -999;
		Set<Integer> biomes = new HashSet<>();
		for (int x = -900; x <= 900; x += 9) {
			for (int z = -900; z <= 900; z += 9) {
				int y = land.surface(arrival.getX() + x, arrival.getZ() + z);
				low = Math.min(low, y);
				high = Math.max(high, y);
				biomes.add(land.biome(arrival.getX() + x, arrival.getZ() + z));
			}
		}
		System.out.println("land from " + low + " to " + high + " biomes " + biomes);
		assertTrue(low < 72 && high > 160, "gullies and a mound: " + low + " to " + high);
		assertEquals(copy.biomes().size(), biomes.size(), "every biome is somewhere near");
	}

	/** Water in a clay pan has something round it and under it, also where the fields go down in steps. */
	@Test
	void theWaterStaysInItsPans() {
		Map<Long, BlockState[]> columns = new HashMap<>();
		Set<BlockPos> water = new HashSet<>();
		Deque<BlockPos> open = new ArrayDeque<>();
		List<String> leaks = new ArrayList<>();
		int pans = 0;
		for (int x = arrival.getX() - 900; x <= arrival.getX() + 900; x += 6) {
			for (int z = arrival.getZ() - 900; z <= arrival.getZ() + 900; z += 6) {
				BlockPos first = new BlockPos(x, land.surface(x, z) + 1, z);
				if (at(columns, first).getFluidState().isEmpty() || !water.add(first)) {
					continue;
				}
				pans++;
				open.add(first);
				while (!open.isEmpty()) {
					BlockPos here = open.poll();
					for (Direction way : Direction.values()) {
						BlockPos next = here.relative(way);
						BlockState beside = at(columns, next);
						if (way != Direction.UP && beside.isAir()) {
							leaks.add(here.toShortString());
						} else if (!beside.getFluidState().isEmpty() && water.add(next)) {
							open.add(next);
						}
					}
				}
			}
		}
		System.out.println(pans + " pans with " + water.size() + " blocks of water, " + leaks.size() + " of them run off");
		assertEquals(List.of(), leaks.stream().limit(5).toList());
		assertTrue(pans > 20, pans + " pans");
	}

	private static BlockState at(Map<Long, BlockState[]> columns, BlockPos at) {
		return columns.computeIfAbsent(BlockPos.asLong(at.getX(), 0, at.getZ()), key -> Columns.one(land, at.getX(), at.getZ(), MIN_Y, HEIGHT))[at.getY() - MIN_Y];
	}

	private static Set<String> listed(String tag) throws Exception {
		Set<String> listed = new HashSet<>();
		try (var in = RanksLandTest.class.getResourceAsStream("/data/minecraft/tags/block/" + tag + ".json")) {
			assertNotNull(in);
			com.google.gson.JsonParser.parseReader(new java.io.InputStreamReader(in, java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("values")
				.forEach(each -> listed.add(each.getAsString()));
		}
		return listed;
	}

	/** The game's height map sees only what this tag lists. Ground that is left out has creatures, ore and grass at the bottom of the world. */
	@Test
	void theGroundCountsInTheHeightMap() throws Exception {
		Set<String> listed = listed("blocks_motion_no_leaves");
		Set<String> missing = new java.util.TreeSet<>();
		BuiltInRegistries.BLOCK.entrySet().stream().filter(each -> each.getKey().identifier().getPath().startsWith("ranks_"))
			.filter(each -> !each.getValue().defaultBlockState().getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).isEmpty())
			.map(each -> each.getKey().identifier().toString()).filter(each -> !listed.contains(each)).forEach(missing::add);
		assertEquals(Set.of(), missing);
		assertTrue(listed.contains("civilcraft:ranks_loess"));
		// Bamboo stands in the wet clay, and without this it falls over the first time it grows.
		assertTrue(listed("supports_bamboo").contains("civilcraft:ranks_slip"));
		// The same goes for grass and bushes on the land and round every place on it.
		assertTrue(listed("supports_vegetation").containsAll(Set.of("civilcraft:ranks_loess", "civilcraft:ranks_old_soil", "civilcraft:ranks_rammed")));
	}

	/** Writes boxes of the land, counted from where people step out, for the drawing tool when a folder is named. */
	@Test
	void picturesForTheEye() throws Exception {
		String folder = System.getenv("ARMY_RENDER");
		org.junit.jupiter.api.Assumptions.assumeTrue(folder != null && !folder.isBlank());
		for (String line : Files.readAllLines(Path.of(folder, "boxes.txt"))) {
			String[] p = line.trim().split("\\s+");
			if (p.length < 7) {
				continue;
			}
			int[] n = new int[6];
			for (int i = 0; i < 6; i++) {
				n[i] = Integer.parseInt(p[i + 1]) + (i < 2 ? arrival.getX() : i > 3 ? arrival.getZ() : 0);
			}
			Voxels v = new Voxels(land, n[0], n[1], n[4], n[5], n[2], n[3]);
			Map<BlockState, Integer> ids = new LinkedHashMap<>();
			for (BlockState state : v.states) {
				ids.computeIfAbsent(state, s -> ids.size());
			}
			try (var out = new java.io.DataOutputStream(new java.io.BufferedOutputStream(new java.util.zip.GZIPOutputStream(Files.newOutputStream(Path.of(folder, p[0] + ".vox")))))) {
				out.write(("{\"from\":[" + (n[0] - arrival.getX()) + "," + n[2] + "," + (n[4] - arrival.getZ()) + "],\"size\":[" + v.sx + "," + v.sy + "," + v.sz + "],\"states\":" + ids.size() + "}\n").getBytes());
				for (BlockState state : ids.keySet()) {
					String text = state.toString();
					out.write((text.substring(6, text.indexOf('}')) + text.substring(text.indexOf('}') + 1) + "\n").getBytes());
				}
				for (BlockState state : v.states) {
					out.writeShort(ids.get(state));
				}
			}
		}
	}
}

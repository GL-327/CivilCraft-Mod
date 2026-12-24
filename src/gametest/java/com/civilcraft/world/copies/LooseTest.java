package com.civilcraft.world.copies;

import com.civilcraft.world.copies.land.Land;
import com.civilcraft.world.copies.piece.SetPiece;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.VineBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;

/**
 * What the dresser of a copy puts on its ground has to be able to stand there, or it falls off as soon as something beside it changes. A
 * flower only stands on soil the game has on a list. Looks at a few chunks of every kind of land and of every great piece in some of the
 * copies. The environment variable {@code CC_LOOSE} picks them by label, with commas, or all of them with {@code all}.
 */
public class LooseTest {
	private static final List<String> USUAL = List.of("A6", "B3", "C7");
	private static final int FAR = 900, MESH = 36, REACH = 1, ALONG = 6;

	private final Map<String, Integer> many = new HashMap<>();
	private final Map<String, String> where = new HashMap<>();
	private static final Map<String, String> FIRST = new HashMap<>();

	@GameTest(maxTicks = 100_000)
	public void nothingInACopyFallsOff(GameTestHelper helper) {
		String chosen = System.getenv("CC_LOOSE");
		List<Copy> copies = chosen == null || chosen.isBlank() ? USUAL.stream().map(Copies::byLabel).toList()
			: chosen.equals("all") ? List.copyOf(Copies.all()) : java.util.Arrays.stream(chosen.split(",")).map(Copies::byLabel).toList();
		Deque<Copy> left = new ArrayDeque<>(copies);
		helper.onEachTick(() -> {
			Copy copy = left.poll();
			if (copy != null) {
				look(copy);
				return;
			}
			many.entrySet().stream().sorted((a, b) -> b.getValue() - a.getValue()).forEach(each -> System.out.println("[loose] " + each.getValue() + " " + each.getKey() + " | " + where.get(each.getKey()) + " | first at " + FIRST.get(each.getKey())));
			helper.assertTrue(many.isEmpty(), many.size() + " kinds of things would fall off, the most common: " + many.entrySet().stream().max(Map.Entry.comparingByValue()).map(each -> each.getKey() + " in " + where.get(each.getKey())).orElse(""));
			helper.succeed();
		});
	}

	private void look(Copy copy) {
		ServerLevel level = CopyWorlds.level(copy);
		BlockPos in = CopyWorlds.sites(copy).arrival();
		Land land = ((CopyGen) level.getChunkSource().getGenerator()).land();
		Map<Integer, int[]> lands = new TreeMap<>();
		for (int ring = 0; ring <= FAR; ring += MESH) {
			for (int along = -ring; along <= ring; along += MESH) {
				for (int[] at : new int[][] {{along, -ring}, {along, ring}, {-ring, along}, {ring, along}}) {
					lands.putIfAbsent(land.biome(in.getX() + at[0], in.getZ() + at[1]), new int[] {in.getX() + at[0], in.getZ() + at[1]});
				}
			}
		}
		Map<String, Integer> here = new HashMap<>();
		List<int[]> spots = new ArrayList<>(lands.values());
		spots.add(new int[] {in.getX(), in.getZ()});
		// A great piece is worked out block by block and no drawing of it can be looked at, so some of it is made here.
		for (SetPiece piece : land.pieces()) {
			var box = piece.bounds();
			for (int i = 0; i < ALONG * ALONG; i++) {
				spots.add(new int[] {box.minX() + (box.maxX() - box.minX()) * (2 * (i % ALONG) + 1) / (2 * ALONG), box.minZ() + (box.maxZ() - box.minZ()) * (2 * (i / ALONG) + 1) / (2 * ALONG)});
			}
		}
		for (int[] spot : spots) {
			for (int cx = (spot[0] >> 4) - REACH; cx <= (spot[0] >> 4) + REACH; cx++) {
				for (int cz = (spot[1] >> 4) - REACH; cz <= (spot[1] >> 4) + REACH; cz++) {
					level.getChunk(cx, cz);
				}
			}
		}
		for (int[] spot : spots) {
			// What stands at the rim of the loaded land may ask for something that is not there yet.
			look(level, level.getChunk(spot[0] >> 4, spot[1] >> 4), here);
		}
		here.forEach((kind, count) -> {
			many.merge(kind, count, Integer::sum);
			where.merge(kind, copy.label, (a, b) -> a.length() > 60 ? a : a + " " + b);
		});
		System.out.println("[loose] " + copy.label + ": " + here.values().stream().mapToInt(Integer::intValue).sum() + " things of " + here.size() + " kinds in " + lands.size() + " lands");
	}

	private static void look(ServerLevel level, LevelChunk chunk, Map<String, Integer> found) {
		LevelChunkSection[] sections = chunk.getSections();
		BlockPos.MutableBlockPos at = new BlockPos.MutableBlockPos();
		for (int i = 0; i < sections.length; i++) {
			if (sections[i].hasOnlyAir()) {
				continue;
			}
			int low = chunk.getSectionYFromSectionIndex(i) << 4;
			for (int cell = 0; cell < 4096; cell++) {
				BlockState state = sections[i].getBlockState(cell & 15, cell >> 8, cell >> 4 & 15);
				// The original's own trees leave vines behind that hold on to nothing, as they do in any world.
				if (state.isAir() || state.getBlock() instanceof VineBlock) {
					continue;
				}
				at.set(chunk.getPos().getMinBlockX() + (cell & 15), low + (cell >> 8), chunk.getPos().getMinBlockZ() + (cell >> 4 & 15));
				if (!state.canSurvive(level, at)) {
					String kind = name(state) + " over " + name(level.getBlockState(at.below()));
					found.merge(kind, 1, Integer::sum);
					FIRST.putIfAbsent(kind, at.toShortString());
				}
			}
		}
	}

	private static String name(BlockState state) {
		return BuiltInRegistries.BLOCK.getKey(state.getBlock()).getPath();
	}
}

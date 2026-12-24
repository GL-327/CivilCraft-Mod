package com.civilcraft.world.structure;

import com.civilcraft.CivilCraft;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.Reader;
import java.lang.reflect.InvocationHandler;
import java.lang.reflect.Proxy;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Stream;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Whatever a structure is drawn with has to be able to stay where it is. A flower on bare stone or a lantern under a leaf hangs on until
 * somebody touches the block beside it, and then it drops. Every structure is looked at as it is drawn, on grass. What would fall is
 * printed with its cell, and {@code tools/stands.py} mends the drawings from that.
 */
public class StandsTest {
	private static final int SHOWN = 12;

	@GameTest(maxTicks = 100)
	public void nothingInAStructureFallsOff(GameTestHelper helper) throws IOException {
		Path folder = FabricLoader.getInstance().getModContainer(CivilCraft.MOD_ID).orElseThrow().findPath("data/civilcraft/structure_specs").orElseThrow();
		List<Path> files;
		try (Stream<Path> all = Files.list(folder)) {
			files = all.filter(file -> file.toString().endsWith(".json")).sorted().toList();
		}
		Map<String, Integer> kinds = new HashMap<>();
		List<String> wrong = new ArrayList<>();
		for (Path file : files) {
			String id = file.getFileName().toString().replace(".json", "");
			StructureSpec spec;
			try (Reader reader = Files.newBufferedReader(file)) {
				spec = StructureSpec.parse(id, JsonParser.parseReader(reader).getAsJsonObject());
			}
			LevelReader drawn = drawn(spec);
			int loose = 0;
			for (StructureSpec.Cell cell : spec.cells()) {
				BlockPos at = new BlockPos(cell.x(), cell.y(), cell.z());
				// A path with something built on it only turns to dirt, and nobody can see that.
				if (!cell.state().is(Blocks.DIRT_PATH) && !cell.state().canSurvive(drawn, at)) {
					String below = name(drawn.getBlockState(at.below()));
					System.out.println("[stands] " + id + " " + cell.x() + " " + cell.y() + " " + cell.z() + " " + name(cell.state()) + " " + below);
					kinds.merge(name(cell.state()) + " over " + below, 1, Integer::sum);
					loose++;
				}
			}
			if (loose > 0) {
				wrong.add(id + " " + loose);
			}
		}
		System.out.println("[stands] in all: " + files.size() + " structures, " + wrong.size() + " with something loose, " + kinds.values().stream().mapToInt(Integer::intValue).sum() + " loose things");
		helper.assertTrue(wrong.isEmpty(), wrong.size() + " structures have things that would fall off: " + String.join(", ", wrong.subList(0, Math.min(SHOWN, wrong.size()))));
		helper.succeed();
	}

	/** The drawing as something a block can look round in: grass below it, air about it and a barrel wherever a chest or a book is set later. */
	private static LevelReader drawn(StructureSpec spec) {
		Set<BlockPos> later = new HashSet<>();
		spec.loot().forEach(loot -> later.add(new BlockPos(loot.x(), loot.y(), loot.z())));
		spec.notes().forEach(note -> later.add(new BlockPos(note.x(), note.y(), note.z())));
		return (LevelReader) Proxy.newProxyInstance(LevelReader.class.getClassLoader(), new Class<?>[] {LevelReader.class}, (self, method, arguments) -> switch (method.getName()) {
			case "getBlockState" -> state(spec, later, (BlockPos) arguments[0]);
			case "getFluidState" -> state(spec, later, (BlockPos) arguments[0]).getFluidState();
			case "getBlockEntity" -> null;
			case "getMinY" -> -64;
			case "getHeight" -> arguments == null ? 384 : spec.sizeY();
			case "getRawBrightness", "getMaxLocalRawBrightness", "getBrightness" -> 15;
			default -> {
				if (method.isDefault()) {
					yield InvocationHandler.invokeDefault(self, method, arguments);
				}
				throw new UnsupportedOperationException(method.toString());
			}
		});
	}

	private static BlockState state(StructureSpec spec, Set<BlockPos> later, BlockPos at) {
		boolean inside = at.getX() >= 0 && at.getY() >= 0 && at.getZ() >= 0 && at.getX() < spec.sizeX() && at.getY() < spec.sizeY() && at.getZ() < spec.sizeZ();
		BlockState state = inside ? spec.state(at.getX(), at.getY(), at.getZ()) : Blocks.AIR.defaultBlockState();
		if (!state.isAir()) {
			return state;
		}
		return later.contains(at) ? Blocks.BARREL.defaultBlockState() : at.getY() < Math.max(0, inside ? 0 : spec.ground()) ? Blocks.GRASS_BLOCK.defaultBlockState() : state;
	}

	private static String name(BlockState state) {
		return BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString().replace("minecraft:", "");
	}
}

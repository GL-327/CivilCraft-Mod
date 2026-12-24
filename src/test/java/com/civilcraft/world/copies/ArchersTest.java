package com.civilcraft.world.copies;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import eu.pb4.polymer.blocks.api.BlockModelType;
import eu.pb4.polymer.blocks.api.PolymerBlockResourceUtils;
import eu.pb4.polymer.core.api.block.PolymerBlock;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;

/** The clay archers of E11: that one is put together right whichever way he faces, that he is found again from any block of him and what a client sees. */
class ArchersTest {
	private static final Path MODELS = Path.of("src/main/resources/assets/civilcraft/models/block");

	@BeforeAll
	static void boot() {
		SharedConstants.tryDetectVersion();
		Bootstrap.bootStrap();
		Archers.register();
	}

	/** A world of nothing but what is put in it. */
	private static final class Empty implements BlockGetter {
		final Map<BlockPos, BlockState> blocks = new HashMap<>();

		@Override
		public BlockEntity getBlockEntity(BlockPos pos) {
			return null;
		}

		@Override
		public BlockState getBlockState(BlockPos pos) {
			return blocks.getOrDefault(pos, Blocks.AIR.defaultBlockState());
		}

		@Override
		public FluidState getFluidState(BlockPos pos) {
			return getBlockState(pos).getFluidState();
		}

		@Override
		public int getHeight() {
			return 384;
		}

		@Override
		public int getMinY() {
			return -64;
		}
	}

	private static Empty kneeling(BlockPos foot, int quarter) {
		Empty world = new Empty();
		for (int layer = 0; layer < Archers.HEIGHT; layer++) {
			for (int dx = -1; dx <= 1; dx++) {
				for (int dz = -1; dz <= 1; dz++) {
					BlockState cell = Archers.cell(dx, layer, dz, quarter);
					if (cell != null) {
						world.blocks.put(foot.offset(dx, layer, dz), cell);
					}
				}
			}
		}
		return world;
	}

	@Test
	void anArcherIsFoundFromAnyBlockOfHim() {
		BlockPos foot = new BlockPos(100, 64, -300);
		for (int quarter = 0; quarter < 4; quarter++) {
			Empty world = kneeling(foot, quarter);
			assertEquals(33, world.blocks.size(), "blocks in one");
			int heads = 0;
			for (Map.Entry<BlockPos, BlockState> block : world.blocks.entrySet()) {
				assertTrue(Archers.is(block.getValue()));
				assertEquals(foot, Archers.foot(world, block.getKey(), block.getValue()), "from " + block.getKey().subtract(foot) + " turned " + quarter);
				heads += Archers.isHead(block.getValue()) ? 1 : 0;
			}
			assertEquals(1, heads);
			assertEquals(Archers.head(quarter * 4), world.getBlockState(foot.above(Archers.HEAD_LAYER)), "he looks the way he kneels");
			assertEquals(quarter, Archers.quarter(world, foot));
			// Still found from a block that has just been broken, and not when his legs are gone.
			BlockPos chest = foot.above(3);
			BlockState was = world.blocks.remove(chest);
			assertEquals(foot, Archers.foot(world, chest, was));
			BlockState legs = world.blocks.remove(foot.above());
			assertEquals(foot, Archers.foot(world, foot.above(), legs));
			assertNull(Archers.foot(world, foot.above(4), world.getBlockState(foot.above(4))));
		}
		assertNull(Archers.cell(0, 6, 0, 0));
		assertNull(Archers.cell(2, 0, 0, 0));
	}

	/** His front has more of him in it than his back: the raised knee and the hands are there. Facing west that is towards lower x. */
	@Test
	void heFacesTheWayHeIsTurned() {
		int[][] front = {{-1, 0}, {0, -1}, {1, 0}, {0, 1}};
		for (int quarter = 0; quarter < 4; quarter++) {
			assertNotNull(Archers.cell(front[quarter][0], 3, front[quarter][1], quarter), "hands in front");
			assertNull(Archers.cell(-front[quarter][0], 3, -front[quarter][1], quarter), "and nothing behind his back");
		}
		assertEquals(0, Archers.way(0, 0, -10, 0), "west");
		assertEquals(4, Archers.way(0, 0, 0, -10), "north");
		assertEquals(8, Archers.way(0, 0, 10, 0), "east");
		assertEquals(12, Archers.way(0, 0, 0, 10), "south");
		assertEquals(2, Archers.way(0, 0, -10, -10), "north west");
		assertEquals(45, Archers.degrees(0, 0, -10, -10), 1e-9);
	}

	@Test
	void everyWayOfLookingIsAStateOfItsOwnThatLetsLightBy() {
		Set<BlockState> shown = new HashSet<>();
		for (int way = 0; way < Archers.WAYS; way++) {
			BlockState state = Archers.head(way), client = ((PolymerBlock) state.getBlock()).getPolymerBlockState(state, null);
			assertTrue(client.getBlock() instanceof LeavesBlock, "a borrowed leaf");
			assertTrue(shown.add(client), "way " + way + " looks like another");
			assertEquals(0, state.getLightDampening());
		}
		for (int quarter = 0; quarter < 4; quarter++) {
			for (BlockState state : new BlockState[] {Archers.cell(0, 1, 0, quarter), Archers.cell(0, 3, 0, quarter), Archers.bookend(quarter)}) {
				assertTrue(shown.add(((PolymerBlock) state.getBlock()).getPolymerBlockState(state, null)));
			}
		}
		assertEquals(28, shown.size());
		BlockState solid = Archers.cell(1, 0, 1, 0);
		assertEquals(Blocks.BARRIER.defaultBlockState(), ((PolymerBlock) solid.getBlock()).getPolymerBlockState(solid, null));
		assertFalse(solid.isRandomlyTicking());
		int left = PolymerBlockResourceUtils.getBlocksLeft(BlockModelType.LEAVES);
		System.out.println("leaf states left after the archers: " + left);
		assertTrue(left > 20, "leaf states left for others: " + left);
	}

	@Test
	void everyModelIsWrittenAndStaysInItsReach() throws IOException {
		int faces = 0;
		for (String name : new String[] {"ranks_archer", "ranks_archer_body", "ranks_archer_head", "ranks_archer_head_1", "ranks_archer_head_2", "ranks_archer_head_3", "ranks_bookend"}) {
			JsonObject model = JsonParser.parseString(Files.readString(MODELS.resolve(name + ".json"))).getAsJsonObject();
			assertFalse(model.get("ambientocclusion").getAsBoolean(), name);
			for (JsonElement each : model.getAsJsonArray("elements")) {
				JsonObject element = each.getAsJsonObject();
				for (String corner : new String[] {"from", "to"}) {
					for (JsonElement value : element.getAsJsonArray(corner)) {
						assertTrue(value.getAsDouble() >= -16 && value.getAsDouble() <= 32, name + " reaches out to " + value);
					}
				}
				if (!name.equals("ranks_bookend") && !name.contains("head_")) {
					faces += element.getAsJsonObject("faces").size();
				}
			}
		}
		assertTrue(faces <= 300, "thousands are in view at once, so he may not have too many faces: " + faces);
		assertTrue(Files.exists(Path.of("src/main/resources/assets/civilcraft/textures/block/ranks_archer.png")));
	}
}

package com.civilcraft.world;

import eu.pb4.polymer.blocks.api.BlockModelType;
import eu.pb4.polymer.blocks.api.PolymerBlockResourceUtils;
import java.util.List;
import net.fabricmc.fabric.api.gametest.v1.GameTest;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.levelgen.Heightmap;

/**
 * Everything of ours that somebody can stand on counts as ground for the game's map of heights. The game keeps a list of what does, so a new
 * block has to be written into data/minecraft/tags/block/blocks_motion_no_leaves.json. Without it rain falls through a roof of it and what is
 * put on the ground ends up inside it.
 */
public class GroundTest {
	/** A client without the mod sees our blocks as looks the game never uses. There is only so many of those, and the server will not start without. */
	@GameTest
	public void thereAreLooksLeftForMoreBlocks(GameTestHelper helper) {
		int left = PolymerBlockResourceUtils.getBlocksLeft(BlockModelType.FULL_BLOCK);
		System.out.println("[ground] looks left for " + left + " more solid blocks");
		helper.assertTrue(left >= 20, "Only " + left + " more solid blocks can be shown");
		helper.succeed();
	}

	@GameTest
	public void everySolidBlockOfOursIsGround(GameTestHelper helper) {
		List<Block> ours = BuiltInRegistries.BLOCK.stream().filter(block -> "civilcraft".equals(BuiltInRegistries.BLOCK.getKey(block).getNamespace())).toList();
		List<String> missing = ours.stream()
			.filter(block -> !(block instanceof LeavesBlock) && !block.defaultBlockState().getCollisionShape(helper.getLevel(), BlockPos.ZERO).isEmpty())
			.filter(block -> !block.defaultBlockState().is(BlockTags.BLOCKS_MOTION_IN_HEIGHTMAP_NO_LEAVES))
			.map(block -> BuiltInRegistries.BLOCK.getKey(block).toString()).sorted().toList();
		if (!missing.isEmpty()) {
			System.out.println("[ground] missing " + String.join(" ", missing));
		}
		helper.assertTrue(!ours.isEmpty(), "There are no blocks of ours at all");
		helper.assertTrue(missing.isEmpty(), missing.size() + " solid blocks are no ground, the first are " + missing.subList(0, Math.min(6, missing.size())));

		// And one of them as it is used: a roof of it is where the sky ends.
		BlockPos corner = helper.absolutePos(new BlockPos(1, 1, 1));
		BlockPos roof = corner.atY(helper.getLevel().getHeight(Heightmap.Types.MOTION_BLOCKING, corner.getX(), corner.getZ()) + 4);
		Block block = ours.stream().filter(each -> each.defaultBlockState().isCollisionShapeFullBlock(helper.getLevel(), BlockPos.ZERO)).findFirst().orElseThrow();
		helper.getLevel().setBlock(roof, block.defaultBlockState(), Block.UPDATE_ALL);
		int top = helper.getLevel().getHeight(Heightmap.Types.MOTION_BLOCKING, roof.getX(), roof.getZ());
		helper.getLevel().removeBlock(roof, false);
		helper.assertTrue(top == roof.getY() + 1, "Rain would fall through a roof of " + block + ", down to " + top);
		helper.succeed();
	}
}

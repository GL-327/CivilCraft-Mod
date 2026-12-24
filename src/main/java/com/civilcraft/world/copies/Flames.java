package com.civilcraft.world.copies;

import com.civilcraft.core.Ids;
import com.civilcraft.world.copies.kinds.GreatFire;
import eu.pb4.polymer.core.api.block.PolymerBlock;
import net.fabricmc.fabric.api.networking.v1.context.PacketContext;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.MapColor;

/**
 * The flames of D12, The Great Fire. They are not fire. The server holds a block that never ticks, never lights anything, never goes
 * out and has no collision, and each client is shown a plain fire block, so it looks like the real thing and costs the server
 * nothing at all. Nothing in the copy places a real fire block, and {@link #keepsFire} tells the fire block itself to leave
 * everything alone there in case somebody lights one.
 */
public final class Flames {
	public static final String ID = "jetty_flame";
	private static Block flame;

	private Flames() {
	}

	/** Registers the block once. */
	public static synchronized Block block() {
		if (flame == null) {
			Identifier id = Ids.of(ID);
			flame = BuiltInRegistries.BLOCK.containsKey(id) ? BuiltInRegistries.BLOCK.getValue(id) : Registry.register(BuiltInRegistries.BLOCK, id,
				new Flame(BlockBehaviour.Properties.of().setId(ResourceKey.create(Registries.BLOCK, id)).mapColor(MapColor.FIRE).noCollision().noOcclusion().instabreak()
					.replaceable().lightLevel(state -> 13).noLootTable()));
		}
		return flame;
	}

	/** Whether a world is one where a real fire block may not tick: it neither spreads nor burns what is next to it. */
	public static boolean keepsFire(ServerLevel level) {
		Copy copy = Copies.of(level);
		return copy instanceof GreatFire;
	}

	/** Whether a block is one of these flames. */
	public static boolean is(BlockState state) {
		return flame != null && state.is(flame);
	}

	public static boolean is(ServerLevel level, BlockPos at) {
		return is(level.getBlockState(at));
	}

	private static final class Flame extends Block implements PolymerBlock {
		Flame(Properties properties) {
			super(properties);
		}

		@Override
		public BlockState getPolymerBlockState(BlockState state, PacketContext context) {
			return Blocks.FIRE.defaultBlockState();
		}
	}
}

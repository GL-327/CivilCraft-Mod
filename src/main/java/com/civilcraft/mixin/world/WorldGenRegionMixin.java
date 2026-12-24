package com.civilcraft.mixin.world;

import com.civilcraft.world.copies.land.Rooms;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** No branch of a tree beside a place in a copy grows into its rooms. */
@Mixin(WorldGenRegion.class)
abstract class WorldGenRegionMixin {
	@Inject(method = "setBlock(Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/block/state/BlockState;II)Z", at = @At("HEAD"), cancellable = true)
	private void civilcraft$keepOut(BlockPos pos, BlockState state, int flags, int limit, CallbackInfoReturnable<Boolean> info) {
		if (Rooms.inside(pos)) {
			info.setReturnValue(false);
		}
	}
}

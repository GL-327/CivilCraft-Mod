package com.civilcraft.mixin.world;

import com.civilcraft.world.capitol.Capitol;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

@Mixin(ServerLevel.class)
abstract class ServerLevelMixin {
	/** Nothing in the Capitol grows, dries out, melts or is snowed under, so it stays the way it was built. */
	@ModifyVariable(method = "tickChunk", at = @At("HEAD"), argsOnly = true)
	private int civilcraft$keptGrounds(int tickSpeed, LevelChunk chunk) {
		return tickSpeed > 0 && Capitol.keeps((ServerLevel) (Object) this, chunk.getPos()) ? 0 : tickSpeed;
	}
}

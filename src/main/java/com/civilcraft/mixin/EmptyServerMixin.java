package com.civilcraft.mixin;

import com.civilcraft.core.Tasks;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import net.minecraft.server.MinecraftServer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/** Keeps an empty server awake until what it has begun is done: the Capitol while it is being built, a restart that is counting down. */
@Mixin(MinecraftServer.class)
abstract class EmptyServerMixin {
	@Shadow
	private int emptyTicks;

	/** No seconds at all means never. The minute begins again afterwards, so the game saves before it goes to sleep as it always does. */
	@ModifyExpressionValue(method = "tickServer", at = @At(value = "INVOKE", target = "Lnet/minecraft/server/MinecraftServer;pauseWhenEmptySeconds()I", ordinal = 0))
	private int civilcraft$finishFirst(int seconds) {
		if (seconds <= 0 || !Tasks.pressing()) {
			return seconds;
		}
		emptyTicks = 0;
		return 0;
	}
}

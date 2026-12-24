package com.civilcraft.mixin.world;

import com.civilcraft.world.copies.kinds.OneGust;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * The game puts somebody back who has come further in a tick than it thinks anybody can. After a hitch of a third of a second that is everybody
 * whom the machine of The First Flight has thrown, in the middle of their flight. The wind is allowed to be as fast as it is.
 */
@Mixin(ServerGamePacketListenerImpl.class)
abstract class CarriedMixin {
	@Shadow
	public ServerPlayer player;

	@Inject(method = "shouldCheckPlayerMovement", at = @At("HEAD"), cancellable = true)
	private void civilcraft$carried(boolean flying, CallbackInfoReturnable<Boolean> info) {
		if (OneGust.flies(player)) {
			info.setReturnValue(false);
		}
	}
}

package com.civilcraft.mixin;

import com.civilcraft.bedrock.Aim;
import net.minecraft.network.protocol.game.ServerboundPunchPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** A swing at nothing. Runs before the game resets the attack cooldown, so an assisted hit keeps the charge it was swung with. */
@Mixin(ServerGamePacketListenerImpl.class)
abstract class PunchMixin {
	@Shadow
	public ServerPlayer player;

	@Inject(method = "handlePunch", at = @At("HEAD"))
	private void civilcraft$punch(ServerboundPunchPacket packet, CallbackInfo ci) {
		Aim.swung(player);
	}
}

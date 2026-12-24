package com.civilcraft.mixin;

import com.civilcraft.issue.CommandLog;
import net.minecraft.network.protocol.game.ServerboundChatCommandPacket;
import net.minecraft.network.protocol.game.ServerboundChatCommandSignedPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Sees every command a player types, before it runs, so an {@code /issue} report can show the last few. */
@Mixin(ServerGamePacketListenerImpl.class)
abstract class ChatCommandMixin {
	@Shadow
	protected ServerPlayer player;

	@Inject(method = "handleChatCommand", at = @At("HEAD"))
	private void civilcraft$typed(ServerboundChatCommandPacket packet, CallbackInfo ci) {
		CommandLog.typed(player, packet.command());
	}

	@Inject(method = "handleSignedChatCommand", at = @At("HEAD"))
	private void civilcraft$typedSigned(ServerboundChatCommandSignedPacket packet, CallbackInfo ci) {
		CommandLog.typed(player, packet.command());
	}
}

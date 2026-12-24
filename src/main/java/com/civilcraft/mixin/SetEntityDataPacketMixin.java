package com.civilcraft.mixin;

import com.civilcraft.mobs.look.MobLook;
import com.llamalad7.mixinextras.sugar.Local;
import java.util.List;
import net.minecraft.network.protocol.game.ClientboundSetEntityDataPacket;
import net.minecraft.network.syncher.SynchedEntityData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * A mob with a mannequin body glows through the mannequin. The client draws the outline of an invisible mob all the same, so without
 * this the zombie under the body showed as a second outline whenever anything made it glow.
 */
@Mixin(ClientboundSetEntityDataPacket.class)
abstract class SetEntityDataPacketMixin {
	private static final int SHARED_FLAGS = 0;
	private static final int GLOWING = 1 << 6;

	@ModifyVariable(method = "<init>(ILjava/util/List;)V", at = @At("HEAD"), argsOnly = true)
	private static List<SynchedEntityData.DataValue<?>> civilcraft$hideGlow(List<SynchedEntityData.DataValue<?>> values, @Local(argsOnly = true) int entity) {
		if (!MobLook.hidesGear(entity)) {
			return values;
		}
		return values.stream().<SynchedEntityData.DataValue<?>>map(SetEntityDataPacketMixin::civilcraft$dark).toList();
	}

	@SuppressWarnings("unchecked")
	private static SynchedEntityData.DataValue<?> civilcraft$dark(SynchedEntityData.DataValue<?> value) {
		if (value.id() != SHARED_FLAGS || !(value.value() instanceof Byte flags) || (flags & GLOWING) == 0) {
			return value;
		}
		SynchedEntityData.DataValue<Byte> bytes = (SynchedEntityData.DataValue<Byte>) value;
		return new SynchedEntityData.DataValue<>(SHARED_FLAGS, bytes.serializer(), (byte) (flags & ~GLOWING));
	}
}

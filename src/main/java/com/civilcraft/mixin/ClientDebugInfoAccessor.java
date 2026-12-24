package com.civilcraft.mixin;

import net.minecraft.server.network.ClientDebugInfo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** The client brand the server keeps from the configuration phase. The game gives no way to read it back. */
@Mixin(ClientDebugInfo.class)
public interface ClientDebugInfoAccessor {
	@Accessor("brand")
	String civilcraft$brand();
}

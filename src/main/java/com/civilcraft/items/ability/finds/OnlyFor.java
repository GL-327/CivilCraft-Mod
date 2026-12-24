package com.civilcraft.items.ability.finds;

import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.VirtualElement;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.phys.Vec3;

/** Displays that one player sees and nobody else. Add the pieces, then {@link #show}. */
public final class OnlyFor {
	final ServerPlayer viewer;
	private final ElementHolder holder;
	private Vec3 at;

	public OnlyFor(ServerPlayer viewer, Vec3 at) {
		this.viewer = viewer;
		this.at = at;
		holder = new ElementHolder() {
			@Override
			public boolean startWatching(ServerGamePacketListenerImpl listener) {
				return listener.getPlayer() == viewer && super.startWatching(listener);
			}
		};
	}

	public <T extends VirtualElement> T add(T element) {
		return holder.addElement(element);
	}

	public void remove(VirtualElement element) {
		holder.removeElement(element);
	}

	public OnlyFor show() {
		new ManualAttachment(holder, viewer.level(), () -> at);
		holder.startWatching(viewer.connection);
		return this;
	}

	public void moveTo(Vec3 to) {
		at = to;
	}

	public void tick() {
		holder.tick();
	}

	public void close() {
		holder.destroy();
	}
}

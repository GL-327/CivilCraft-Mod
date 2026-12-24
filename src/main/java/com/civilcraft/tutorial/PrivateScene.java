package com.civilcraft.tutorial;

import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ChunkAttachment;
import eu.pb4.polymer.virtualentity.api.elements.VirtualElement;
import java.util.UUID;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.Vec3;

/**
 * Packet-only elements that exactly one player is ever sent. The holder refuses every other listener, so the ground round the
 * tutorial, its arrows, its boss and its doorway stay empty for everybody else however many stand beside the player.
 */
final class PrivateScene {
	private final ServerPlayer owner;
	private final ServerLevel level;
	private final Vec3 origin;
	private final ElementHolder holder;
	private boolean attached;
	private boolean dead;

	PrivateScene(ServerPlayer owner, Vec3 origin) {
		this.owner = owner;
		this.level = owner.level();
		this.origin = origin;
		UUID id = owner.getUUID();
		this.holder = new ElementHolder() {
			@Override
			public boolean startWatching(ServerGamePacketListenerImpl listener) {
				return listener.getPlayer().getUUID().equals(id) && super.startWatching(listener);
			}
		};
	}

	ElementHolder holder() {
		return holder;
	}

	Vec3 origin() {
		return origin;
	}

	<T extends VirtualElement> T add(T element, double x, double y, double z) {
		element.setOffset(new Vec3(x, y, z));
		holder.addElement(element);
		return element;
	}

	/** Starts showing to the owner. False when the ground there is not loaded yet; try again later. */
	boolean attach() {
		if (dead) {
			return false;
		}
		if (attached) {
			return true;
		}
		ChunkPos pos = ChunkPos.containing(net.minecraft.core.BlockPos.containing(origin));
		LevelChunk chunk = level.getChunkSource().getChunkNow(pos.x(), pos.z());
		if (chunk == null) {
			return false;
		}
		new ChunkAttachment(holder, chunk, origin, false);
		attached = true;
		if (!holder.getWatchingPlayers().contains(owner.connection)) {
			holder.startWatching(owner);
		}
		return true;
	}

	/** Sends what changed since the last time. */
	void push() {
		if (attached && !dead) {
			holder.tick();
		}
	}

	/** False once the owner has gone, died or left the world the scene stands in. */
	boolean alive() {
		return !dead && !owner.isRemoved() && owner.level() == level;
	}

	void destroy() {
		if (!dead) {
			dead = true;
			holder.destroy();
		}
	}
}

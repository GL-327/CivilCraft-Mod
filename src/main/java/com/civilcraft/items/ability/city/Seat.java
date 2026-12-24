package com.civilcraft.items.ability.city;

import com.civilcraft.bedrock.Platform;
import com.civilcraft.core.Tasks;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Carries one player along: a Java player sits on an item display, which glides, and a Bedrock player in a minecart, as in the trains of the
 * city. It only goes where a standing body has room, and whoever leaves it comes to stand in the last such place. From the air they float
 * down, and from over the void or lava they are put back over the last firm ground they passed.
 */
public final class Seat {
	/** Ticks the client takes from one place to the next. Displays that belong to a rider use the same. */
	public static final int GLIDE = 3;
	private static final String TAG = "civilcraft_city_seat";
	private static final int FLOAT = 240;
	/** Somebody can float down this far before the effect ends. */
	private static final int DEEP = 60;
	private static final Set<Entity> LIVE = Collections.newSetFromMap(new IdentityHashMap<>());

	public final ServerPlayer rider;
	private final Entity entity;
	private Vec3 feet;
	private Vec3 firm;
	private double low;

	private Seat(ServerPlayer rider, Entity entity, Vec3 feet) {
		this.rider = rider;
		this.entity = entity;
		this.feet = feet;
		this.firm = rider.position();
	}

	static void init() {
		// What a crash left behind belongs to nobody.
		ServerEntityEvents.ENTITY_LOAD.register((entity, level) -> {
			if (entity.entityTags().contains(TAG) && !LIVE.contains(entity)) {
				Tasks.later(1, entity::discard);
			}
		});
	}

	/** Something without a look that moves and that a scene can follow. End it with {@link #drop}. */
	public static @Nullable Entity carrier(ServerLevel level, Vec3 at, boolean cart) {
		Entity entity = (cart ? EntityTypes.MINECART : EntityTypes.ITEM_DISPLAY).create(level, EntitySpawnReason.TRIGGERED);
		if (entity == null) {
			return null;
		}
		entity.addTag(TAG);
		entity.setNoGravity(true);
		entity.setPermanentlyInvulnerable(true);
		if (entity instanceof Display display) {
			display.setPosRotInterpolationDuration(GLIDE);
		}
		entity.setPos(at);
		LIVE.add(entity);
		level.addFreshEntity(entity);
		return entity;
	}

	public static void drop(@Nullable Entity carrier) {
		if (carrier != null) {
			LIVE.remove(carrier);
			carrier.discard();
		}
	}

	public static boolean fits(ServerPlayer player, Vec3 feet) {
		return player.level().hasChunkAt(BlockPos.containing(feet)) && player.level().getWorldBorder().isWithinBounds(BlockPos.containing(feet))
			&& player.level().noCollision(player, player.getDimensions(Pose.STANDING).makeBoundingBox(feet));
	}

	/** Sits a player down with their feet, if they stood up, at a place. Null when there is no room or they cannot sit. */
	public static @Nullable Seat take(ServerPlayer player, Vec3 feet, boolean room) {
		if (player.isSpectator() || player.isSleeping() || room && !fits(player, feet)) {
			return null;
		}
		Entity entity = carrier(player.level(), feet, Platform.isBedrock(player));
		if (entity == null) {
			return null;
		}
		Seat seat = new Seat(player, entity, room ? feet : player.position());
		seat.place(feet);
		player.stopRiding();
		if (!player.startRiding(entity, true, true)) {
			drop(entity);
			return null;
		}
		return seat;
	}

	/** Lets the rider sit this much lower than somebody on a bench would, right on something flat. They still get up where they fit. */
	public Seat low(double blocks) {
		low = entity instanceof Display ? blocks : 0;
		place(feet);
		return this;
	}

	/** False once the rider has got up, by sneaking or in any other way. */
	public boolean taken() {
		return !entity.isRemoved() && rider.getVehicle() == entity;
	}

	/** Goes on to the next place. False, without moving, when a body has no room there. */
	public boolean move(Vec3 to) {
		if (!fits(rider, to)) {
			return false;
		}
		feet = to;
		if (isFirm(rider.level(), to)) {
			firm = to;
		}
		place(to);
		rider.resetFallDistance();
		return true;
	}

	private void place(Vec3 at) {
		entity.setPos(at.x, at.y + (entity instanceof Display ? 0.62 : 0.1) - low, at.z);
		entity.setDeltaMovement(Vec3.ZERO);
	}

	/** Gets the rider up and sees them safely to the ground. */
	public void leave() {
		boolean here = rider.isAlive() && !rider.isRemoved() && rider.level() == entity.level();
		if (rider.getVehicle() == entity) {
			rider.stopRiding();
		}
		drop(entity);
		if (!here) {
			return;
		}
		Vec3 to = isFirm(rider.level(), feet) ? feet : firm;
		if (rider.hasDisconnected()) {
			rider.setPos(to);
		} else {
			rider.teleportTo(to.x, to.y, to.z);
		}
		rider.resetFallDistance();
		if (rider.level().noCollision(rider, rider.getBoundingBox().move(0, -1.2, 0))) {
			rider.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, FLOAT, 0, false, false));
		}
	}

	/** Whether somebody who floats down from here comes to stand on something that does them no harm. */
	static boolean isFirm(ServerLevel level, Vec3 feet) {
		BlockPos.MutableBlockPos at = BlockPos.containing(feet).mutable();
		for (int i = 0; i < DEEP && at.getY() >= level.getMinY(); i++, at.move(0, -1, 0)) {
			BlockState state = level.getBlockState(at);
			if (state.getFluidState().is(FluidTags.LAVA) || state.is(Blocks.FIRE) || state.is(Blocks.SOUL_FIRE) || state.is(Blocks.CACTUS)
				|| state.is(Blocks.MAGMA_BLOCK) || state.is(Blocks.CAMPFIRE) || state.is(Blocks.SOUL_CAMPFIRE)) {
				return false;
			}
			if (!state.getFluidState().isEmpty() || !state.getCollisionShape(level, at).isEmpty()) {
				return true;
			}
		}
		return false;
	}
}

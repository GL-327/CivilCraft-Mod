package com.civilcraft.items.ability.city;

import com.civilcraft.core.combat.CombatTag;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.vfx.Terrain;
import com.civilcraft.world.capitol.Capitol;
import com.civilcraft.world.copies.Copies;
import com.civilcraft.world.travel.FastTravel;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Key to the City: turned in the air it opens a doorway to the Capitol. Anybody may walk in for as long as whoever turned it is in this world. */
final class CityKey extends Act {
	private static final int STAYS = 400;
	private static final double[] AHEAD = {2.6, 2.2, 1.8, 1.4};
	private static final double TALL = 4.5;
	/** Ticks until the key is back in the hand. */
	private static final int IN_THE_LOCK = 20;

	private final Vec3 foot;
	private final Direction front;
	private final CityGate gate;
	private final Threshold threshold;
	private final Away key;

	private CityKey(AbilityUse use, Vec3 foot, Direction front, float size) {
		super(use.player());
		this.foot = foot;
		this.front = front;
		gate = new CityGate(level, foot, front, size);
		threshold = new Threshold(gate.half(), gate.high());
		key = new Away(owner, use.stack());
	}

	static boolean turn(AbilityUse use) {
		ServerPlayer player = use.player();
		if (!KeyOwner.turnsFor(player, use.stack())) {
			return City.refuse(player, "This key was cut for " + KeyOwner.name(use.stack()) + ". It does not turn for you.");
		}
		if (Act.of(player, CityKey.class) != null) {
			return City.refuse(player, "Your doorway is still open.");
		}
		if (Copies.of(player.level()) != null) {
			return City.refuse(player, "The copy holds you. Leave by its way out.");
		}
		if (Capitol.contains(player.level(), player.blockPosition())) {
			return City.refuse(player, "You are in the Capitol already.");
		}
		if (CombatTag.refuse(player)) {
			return false;
		}
		Vec3 foot = place(player);
		if (foot == null) {
			return City.refuse(player, "There is no room for a doorway here.");
		}
		new CityKey(use, foot, player.getDirection().getOpposite(), Threshold.size(ceiling(player.level(), foot, player))).begin();
		return true;
	}

	/** Ground a few steps ahead with room for somebody to walk on it and nothing in between. */
	private static @Nullable Vec3 place(ServerPlayer player) {
		ServerLevel level = player.level();
		Vec3 ahead = Vec3.directionFromRotation(0, player.getYRot());
		BlockPos.MutableBlockPos scratch = new BlockPos.MutableBlockPos();
		for (double far : AHEAD) {
			Vec3 to = player.position().add(ahead.scale(far));
			double ground = Terrain.surface(level, to.x, to.z, player.getY() + 0.01, 1, 2, scratch);
			if (Double.isNaN(ground) || Math.abs(ground - player.getY()) > 1.1) {
				continue;
			}
			Vec3 foot = new Vec3(to.x, ground, to.z);
			if (level.noCollision(AABB.ofSize(foot.add(0, 1, 0), 0.8, 1.85, 0.8))
				&& level.clip(new ClipContext(player.getEyePosition(), foot.add(0, 1, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player)).getType() == HitResult.Type.MISS) {
				return foot;
			}
		}
		return null;
	}

	private static double ceiling(ServerLevel level, Vec3 foot, ServerPlayer player) {
		Vec3 from = foot.add(0, 1, 0);
		HitResult roof = level.clip(new ClipContext(from, foot.add(0, TALL, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
		return roof.getType() == HitResult.Type.MISS ? TALL : roof.getLocation().y - foot.y;
	}

	@Override
	protected boolean step(int age) {
		if (gate.isGone()) {
			return false;
		}
		if (age == IN_THE_LOCK) {
			key.back();
		}
		if (age < CityGate.OPEN) {
			return true;
		}
		if (age == CityGate.OPEN) {
			City.tell(owner, "&fThe way to the Capitol is open. " + (level.dimension() == Level.OVERWORLD ? "&7Anybody may walk in." : "&7Go last, it shuts behind you."));
		}
		int left = CityGate.OPEN + STAYS - age;
		if (left % 20 == 0) {
			gate.count(left / 20);
		}
		for (ServerPlayer player : List.copyOf(level.players())) {
			if (player.isSpectator() || player.isPassenger() || !player.isAlive() || player.position().distanceToSqr(foot) > 64) {
				continue;
			}
			Vec3 from = player.position().subtract(foot);
			if (threshold.enters(player.getUUID(), from.dot(front.getUnitVec3()), from.dot(front.getCounterClockWise().getUnitVec3()), from.y)) {
				through(player);
			}
		}
		threshold.next();
		return left > 0;
	}

	/** Whoever fights or has only just travelled is told so and stays. */
	private void through(ServerPlayer player) {
		Vec3 from = player.position();
		FastTravel.warpToCapitol(player);
		if (player.level() != level || player.position().distanceToSqr(from) > 4) {
			gate.ripple();
		}
	}

	@Override
	protected void end(boolean cut) {
		key.back();
		gate.shut();
	}
}

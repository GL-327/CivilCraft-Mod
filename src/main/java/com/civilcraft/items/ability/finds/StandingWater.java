package com.civilcraft.items.ability.finds;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Cup from the Well: the well stood up out of the ground and what is in this cup does the same. A column of water carries up whoever steps
 * in, floats them at its top and lands whoever falls into it. No block is placed, so it can stand anywhere and leaves nothing wet.
 */
final class StandingWater extends Act {
	static final int STANDS = 400;
	static final int HIGH = 16;
	static final double WIDE = 1.1;
	private static final double REACH = 14;
	/** Half a block a tick, about two seconds to the top. */
	private static final int LIFT = 9;
	private static final int PART = 3;
	private static final int GROWS = 14;
	/** How long somebody floats who leaves it. From the top it is eighty ticks to the ground. */
	private static final int SOFT = 110;

	private final Vec3 foot;
	private final double high;
	private final AABB column;
	private final Scene scene;
	private final List<ItemDisplayElement> parts = new ArrayList<>();
	private final Set<LivingEntity> carried = new HashSet<>();

	private StandingWater(ServerPlayer owner, Vec3 foot, double high) {
		super(owner);
		this.foot = foot;
		this.high = high;
		column = new AABB(foot.x - WIDE, foot.y - 0.5, foot.z - WIDE, foot.x + WIDE, foot.y + high + 1, foot.z + WIDE);
		scene = Scene.at(level, foot).budget(SceneVfx.Kind.ESSENTIAL, 7);
		int count = (int) Math.ceil(high / PART);
		for (int i = 0; i < count; i++) {
			parts.add(scene.add(Displays.viewRange(Finds.piece("water", part(i, count, 0.02f)), 1.4f)));
		}
		scene.start();
	}

	static boolean pour(AbilityUse use) {
		ServerPlayer player = use.player();
		BlockHitResult hit = Finds.aimed(player, REACH);
		if (hit == null) {
			return City.refuse(player, "There is no ground there to pour it on.");
		}
		Vec3 foot = foot(use.level(), hit);
		double high = room(use.level(), foot);
		if (high < 3) {
			return City.refuse(player, "There is no room for it to stand.");
		}
		StandingWater old = Act.of(player, StandingWater.class);
		if (old != null) {
			old.finish(false);
		}
		new StandingWater(player, foot, high).begin();
		Sfx.play(use.level(), foot, SoundEvents.BUCKET_EMPTY, 1f, 0.7f);
		return true;
	}

	/** In the middle of the block it was poured on, or at the foot of the wall it ran down. */
	private static Vec3 foot(ServerLevel level, BlockHitResult hit) {
		BlockPos pos = hit.getBlockPos();
		if (hit.getDirection() == Direction.UP) {
			return new Vec3(pos.getX() + 0.5, hit.getLocation().y, pos.getZ() + 0.5);
		}
		BlockPos.MutableBlockPos at = pos.relative(hit.getDirection()).mutable();
		for (int i = 0; i < 24 && level.getBlockState(at.below()).getCollisionShape(level, at.below()).isEmpty(); i++) {
			at.move(Direction.DOWN);
		}
		return Vec3.atBottomCenterOf(at);
	}

	/** How high it can stand before it meets a ceiling. */
	static double room(ServerLevel level, Vec3 foot) {
		BlockPos.MutableBlockPos at = BlockPos.containing(foot.x, foot.y + 0.01, foot.z).mutable();
		for (int i = 0; i < HIGH; i++) {
			if (i > 0 && !level.getBlockState(at).getCollisionShape(level, at).isEmpty()) {
				return at.getY() - foot.y;
			}
			at.move(Direction.UP);
		}
		return HIGH;
	}

	private Xf part(int index, int count, float share) {
		float tall = (float) (high / count);
		// It rises out of the cup, so every part starts at the foot.
		return Xf.at(0, tall * (index + 0.5) * share, 0).scale(1.7f * Math.max(0.3f, share), tall / PART * share, 1.7f * Math.max(0.3f, share));
	}

	@Override
	protected boolean step(int age) {
		if (age == 1) {
			pose(1, GROWS);
		} else if (age == STANDS - GROWS) {
			pose(0.02f, GROWS);
			Sfx.play(level, foot, SoundEvents.PLAYER_SPLASH, 0.8f, 0.6f);
		}
		if (age >= GROWS / 2 && age < STANDS - GROWS / 2) {
			carry();
		}
		if (age % 5 == 0) {
			level.sendParticles(ParticleTypes.SPLASH, foot.x, foot.y + 0.1, foot.z, 6, 0.6, 0.05, 0.6, 0.1);
			level.sendParticles(ParticleTypes.SPLASH, foot.x, foot.y + high, foot.z, 4, 0.5, 0.05, 0.5, 0.1);
			Viewers.line(level, foot, foot.add(0, high, 0), Viewers.dust(0x4F9BE8, 2.4f), 1);
		}
		if (age % 24 == 0) {
			Sfx.play(level, foot.add(0, high / 2, 0), SoundEvents.BUBBLE_COLUMN_UPWARDS_AMBIENT, 0.9f, 1f);
		}
		return age < STANDS;
	}

	private void pose(float share, int ticks) {
		for (int i = 0; i < parts.size(); i++) {
			scene.tween(parts.get(i), part(i, parts.size(), share), ticks);
		}
	}

	private void carry() {
		Set<LivingEntity> inside = new HashSet<>(level.getEntitiesOfClass(LivingEntity.class, column, StandingWater::floats));
		for (LivingEntity body : inside) {
			body.resetFallDistance();
			body.clearFire();
			boolean top = body.getY() > foot.y + high - 1;
			if (body.isShiftKeyDown() || top) {
				body.removeEffect(MobEffects.LEVITATION);
				body.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 12, 0, true, false, false));
			} else {
				body.removeEffect(MobEffects.SLOW_FALLING);
				body.addEffect(new MobEffectInstance(MobEffects.LEVITATION, 6, LIFT, true, false, false));
			}
		}
		for (LivingEntity body : carried) {
			if (!inside.contains(body)) {
				let(body);
			}
		}
		carried.clear();
		carried.addAll(inside);
	}

	private static boolean floats(LivingEntity body) {
		return body.isAlive() && !body.isPassenger() && !City.isBoss(body) && !(body instanceof ServerPlayer player && (player.isSpectator() || player.getAbilities().flying));
	}

	/** Whoever steps out of it up there floats down. */
	private static void let(LivingEntity body) {
		body.removeEffect(MobEffects.LEVITATION);
		body.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, SOFT, 0, true, false, false));
	}

	@Override
	protected void end(boolean cut) {
		carried.forEach(StandingWater::let);
		carried.clear();
		scene.stop();
		if (!cut) {
			level.sendParticles(ParticleTypes.SPLASH, foot.x, foot.y + 0.2, foot.z, 40, 0.9, 0.2, 0.9, 0.3);
		}
	}
}

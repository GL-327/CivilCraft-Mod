package com.civilcraft.items.ability.city;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.stats.Vitals;
import com.civilcraft.stats.damage.Damage;
import com.civilcraft.stats.damage.Hit;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Pocket Sky: a dome of night opens over one spot, heals who stands under it and lets six stars fall on whoever comes near. */
final class PocketSky extends Act {
	static final double HIT = 520;
	/** The share of full health a friend gets back each second. */
	static final double MEND = 0.02;
	private static final int TICKS = 240;
	private static final double RADIUS = 3;
	private static final double NEAR = 10;
	private static final int FIRST_STAR = 34;
	private static final int GAP = 30;
	private static final int FALL = 14;
	private static final int STAR = 0xFFE9A6;
	private static final int NIGHT = 0x5468D8;
	/** Sizes that make the pieces six blocks wide. */
	private static final float DOME = 2.034f;
	private static final float RIM = 2.4f;

	private static final class Star {
		final ItemDisplayElement element;
		final LivingEntity target;
		final Vec3 from;
		final int born;
		Vec3 to;
		Vec3 at;

		Star(ItemDisplayElement element, LivingEntity target, Vec3 from, int born) {
			this.element = element;
			this.target = target;
			this.from = from;
			this.born = born;
			this.to = target.position();
			this.at = from;
		}
	}

	private final Vec3 centre;
	private final StarPicks picks = new StarPicks();
	private final List<Star> falling = new ArrayList<>();
	private final Scene scene;
	private final ItemDisplayElement dome;
	private final ItemDisplayElement stars;
	private final ItemDisplayElement rim;
	private final ItemDisplayElement moon;
	private int nextStar = FIRST_STAR;

	private PocketSky(ServerPlayer owner, Vec3 centre) {
		super(owner);
		this.centre = centre;
		scene = Scene.at(level, centre).budget(SceneVfx.Kind.ESSENTIAL, 4 + StarPicks.STARS).javaOnly();
		dome = scene.add(Displays.viewRange(Parts.lit("sky_dome", turned(DOME, 0.03f, -70)), 1f));
		stars = scene.add(Displays.viewRange(Parts.lit("sky_stars", turned(DOME, 0.03f, 150)), 1f));
		rim = scene.add(Displays.viewRange(Parts.lit("sky_rim", turned(RIM, 0.03f, 60)), 1f));
		moon = scene.add(Displays.viewRange(Parts.lit("sky_moon", Xf.at(0, 0.5, 0).scale(0.02f)), 1f));
		scene.start();
	}

	static boolean open(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, PocketSky.class) != null) {
			return false;
		}
		Vec3 feet = player.position();
		double floor = Terrain.surface(use.level(), feet.x, feet.z, feet.y + 0.01, 0, 3, new BlockPos.MutableBlockPos());
		Vec3 centre = Double.isNaN(floor) ? feet : new Vec3(feet.x, floor, feet.z);
		new PocketSky(player, centre).begin();
		Sfx.play(use.level(), centre, SoundEvents.BEACON_ACTIVATE, 1f, 1.5f);
		Sfx.play(use.level(), centre, SoundEvents.ILLUSIONER_CAST_SPELL, 0.9f, 1.3f);
		Sfx.risingChime(use.level(), centre.add(0, 2, 0), 5, 2, 1f);
		return true;
	}

	private static Xf turned(float size, float part, float yaw) {
		return Xf.at(0, 0.04, 0).rotY(yaw).scale(size * part);
	}

	@Override
	protected boolean step(int age) {
		if (age >= TICKS) {
			return false;
		}
		look(age);
		if (age >= 12 && age % 20 == 0) {
			mend();
		}
		if (age >= nextStar && picks.left() > 0) {
			nextStar = age + (drop(age) ? GAP : 5);
		}
		for (Star star : List.copyOf(falling)) {
			if (!fall(star, age)) {
				falling.remove(star);
			}
		}
		return true;
	}

	/** The dome opens, then the stars in it turn slowly one way and the moon goes round the other. */
	private void look(int age) {
		if (age == 1) {
			scene.tween(dome, turned(DOME, 1.07f, 0), 8);
			scene.tween(stars, turned(DOME, 1.07f, 0), 8);
			scene.tween(rim, turned(RIM, 1.07f, 0), 8);
		} else if (age == 9) {
			scene.tween(dome, turned(DOME, 1, 0), 4);
			scene.tween(rim, turned(RIM, 1, 0), 4);
		}
		if (age >= 10 && age % 30 == 10) {
			scene.tween(stars, turned(DOME, 1, 16 * (age / 30 + 1)), 30);
		}
		if (age >= 8 && age % 20 == 8) {
			double a = Math.toRadians(age * 1.6 + 32);
			scene.tween(moon, Xf.at(Math.cos(a) * 1.35, 2.05, Math.sin(a) * 1.35).rotY((float) (90 - Math.toDegrees(a))).rotZ(-20).scale(0.62f), age == 8 ? 10 : 20);
		}
		if (age % 4 == 0) {
			Vec3 at = centre.add((level.getRandom().nextDouble() - 0.5) * 4, level.getRandom().nextDouble() * 2.4, (level.getRandom().nextDouble() - 0.5) * 4);
			level.sendParticles(ParticleTypes.END_ROD, at.x, at.y, at.z, 1, 0.05, 0.05, 0.05, 0.005);
		}
		if (age % 44 == 20) {
			Sfx.play(level, centre.add(0, 2, 0), SoundEvents.AMETHYST_BLOCK_CHIME, 0.7f, 0.6f + level.getRandom().nextFloat() * 0.5f);
		}
		if (age % 8 == 0) {
			Viewers.ring(level, centre.add(0, 0.15, 0), RADIUS, Viewers.dust(NIGHT, 1.6f), 24);
			Viewers.ring(level, centre.add(0, 1.8, 0), 2.4, Viewers.dust(NIGHT, 1.6f), 18);
			Viewers.ring(level, centre.add(0, 2.8, 0), 1, Viewers.dust(STAR, 1.2f), 8);
		}
	}

	private void mend() {
		for (ServerPlayer friend : level.players()) {
			double dx = friend.getX() - centre.x, dz = friend.getZ() - centre.z;
			if (dx * dx + dz * dz <= RADIUS * RADIUS && Math.abs(friend.getY() - centre.y) <= RADIUS && friend.isAlive() && Gear.friendly(owner, friend)
				&& friend.getHealth() < friend.getMaxHealth()) {
				Damage.heal(friend, Vitals.maxHp(friend) * MEND);
				level.sendParticles(ParticleTypes.HEART, friend.getX(), friend.getY() + 2.1, friend.getZ(), 1, 0.2, 0.1, 0.2, 0);
			}
		}
	}

	/** Lets a star go at somebody near the dome who means harm. False when there is nobody. */
	private boolean drop(int age) {
		List<LivingEntity> near = level.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(centre, NEAR * 2, 14, NEAR * 2),
			entity -> Gear.enemies(owner).test(entity) && isAgainstUs(entity) && entity.distanceToSqr(centre) <= NEAR * NEAR);
		UUID id = picks.next(near.stream().map(entity -> new StarPicks.Mark(entity.getUUID(), entity.distanceToSqr(centre))).toList());
		LivingEntity target = near.stream().filter(entity -> entity.getUUID().equals(id)).findFirst().orElse(null);
		if (target == null) {
			return false;
		}
		double a = level.getRandom().nextDouble() * Math.PI * 2;
		Vec3 from = new Vec3(Math.cos(a) * 1.4, 2.6, Math.sin(a) * 1.4);
		ItemDisplayElement element = scene.add(Displays.viewRange(Parts.lit("sky_star", Xf.at(from).scale(0.05f)), 1.2f));
		falling.add(new Star(element, target, from, age));
		Fx.circle(level, target.position().add(0, 0.05, 0), 1.6, STAR, FALL + 2);
		Sfx.play(level, centre.add(from), SoundEvents.FIREWORK_ROCKET_LAUNCH, 0.9f, 1.5f);
		return true;
	}

	private static boolean isAgainstUs(LivingEntity entity) {
		return entity instanceof Enemy || entity instanceof ServerPlayer || entity instanceof Mob mob && mob.getTarget() instanceof ServerPlayer;
	}

	/** One tick of a star on its way: over the dome and down on its target, wherever that has got to. False when it is done. */
	private boolean fall(Star star, int age) {
		if (star.target.isAlive() && !star.target.isRemoved() && star.target.level() == level) {
			star.to = star.target.position().add(0, star.target.getBbHeight() * 0.4, 0);
		}
		double k = (age - star.born) / (double) FALL;
		if (k <= 0) {
			return true;
		}
		if (k > 1) {
			scene.remove(star.element);
			land(centre.add(star.at));
			return false;
		}
		Vec3 end = star.to.subtract(centre);
		Vec3 now = star.from.lerp(end, Math.pow(k, 1.7)).add(0, Math.sin(Math.min(1, k * 1.15) * Math.PI) * 3.6, 0);
		scene.tween(star.element, Xf.at(now).rotY((float) (k * 300)).rotX((float) (k * 260)).scale((float) Math.min(1.1, 0.25 + k * 1.8)), 1);
		Vec3 at = centre.add(now), last = centre.add(star.at);
		Sfx.line(level, last, at, ParticleTypes.END_ROD, 0.5);
		Sfx.line(level, last, at, Viewers.dust(STAR, 1f), 0.35);
		star.at = now;
		return true;
	}

	private void land(Vec3 at) {
		Fx.impact(level, at, 0.8, STAR);
		Fx.burst(level, at, 1.8, STAR, 10, 16, "star4");
		Sfx.play(level, at, SoundEvents.FIREWORK_ROCKET_LARGE_BLAST, 0.9f, 1.4f);
		Sfx.play(level, at, SoundEvents.AMETHYST_BLOCK_CHIME, 1f, 1.6f);
		Damage.area(level, at, 1.7, owner, Hit.ability(HIT, 1.0).ignoringIFrames().knockback(0.35), Gear.enemies(owner));
	}

	/** The night folds up again. */
	@Override
	protected void end(boolean cut) {
		if (scene.isEnded()) {
			return;
		}
		falling.forEach(star -> scene.remove(star.element));
		falling.clear();
		scene.tween(dome, turned(DOME, 0.02f, 80), 9);
		scene.tween(stars, turned(DOME, 0.02f, 40), 9);
		scene.tween(rim, turned(RIM, 0.02f, -80), 9);
		scene.tween(moon, Xf.at(0, 0.3, 0).scale(0.02f), 9);
		scene.lifetime(scene.age() + 11);
		Sfx.play(level, centre, SoundEvents.BEACON_DEACTIVATE, 0.9f, 1.5f);
	}
}

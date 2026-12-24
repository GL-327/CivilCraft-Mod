package com.civilcraft.items.ability.city;

import com.civilcraft.core.Ids;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.stats.damage.DamageEvents;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.Comparator;
import java.util.List;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.NeutralMob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.memory.MemoryModuleType;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Closing Bell: the day is over. Whatever is after somebody nearby forgets about them for a while and goes the other way. */
final class ClosingBell extends Act {
	private static final double NEAR = 10;
	private static final int GOLD = 0xF2C24E;
	private static final int SWINGS = 32;
	/** Words over so many of them, and only dust over the rest of a crowd. */
	private static final int SIGNS = 12;
	/** What a creature still notices, a step or two around it. It is never saved with the creature. */
	private static final Identifier HOME = Ids.of("closing_bell");
	private static final double BLIND = -0.95;

	private final Calm calm = new Calm();
	private final List<Mob> mobs;
	private final Scene scene;
	private final ItemDisplayElement bell;

	private ClosingBell(ServerPlayer owner, List<Mob> mobs) {
		super(owner);
		this.mobs = mobs;
		mobs.forEach(mob -> calm.calm(mob.getUUID(), City.isBoss(mob)));
		scene = Scene.on(owner).budget(SceneVfx.Kind.ESSENTIAL, 1).javaOnly();
		bell = scene.add(Displays.viewRange(Parts.thing(City.BELL, swung(0, 0.1f)), 1f));
		scene.lifetime(SWINGS + 8).start();
	}

	static void init() {
		// Something that swings at somebody out of habit does them no harm, and a blow brings anything back to its senses.
		ServerLivingEntityEvents.ALLOW_DAMAGE.register((entity, source, amount) -> calmer(source.getEntity()) == null);
		DamageEvents.AFTER_HIT.register((victim, attacker, amount, crit, kind) -> {
			ClosingBell act = calmer(victim);
			if (act != null && victim instanceof Mob mob && act.calm.wake(mob.getUUID(), act.age())) {
				widen(mob);
			}
		});
	}

	static boolean ring(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, ClosingBell.class) != null) {
			return false;
		}
		List<Mob> mobs = player.level().getEntitiesOfClass(Mob.class, AABB.ofSize(player.position(), NEAR * 2, NEAR * 2, NEAR * 2),
			mob -> mob.isAlive() && mob.getTarget() != null && mob.distanceToSqr(player) <= NEAR * NEAR && Gear.enemies(player).test(mob) && calmer(mob) == null);
		if (mobs.isEmpty()) {
			return City.refuse(player, "Nothing near you is after anybody.");
		}
		new ClosingBell(player, mobs.stream().sorted(Comparator.comparingDouble(mob -> mob.distanceToSqr(player))).toList()).begin();
		return true;
	}

	/** The bell that keeps a creature calm right now, or null. */
	private static @Nullable ClosingBell calmer(@Nullable Entity entity) {
		if (entity instanceof Mob) {
			for (ClosingBell act : Act.all(ClosingBell.class)) {
				if (act.calm.isCalm(entity.getUUID(), act.age())) {
					return act;
				}
			}
		}
		return null;
	}

	/** The bell over its owner's head, hanging from its handle. */
	private static Xf swung(double degrees, float size) {
		return Xf.at(0, 3.9, 0).rotZ((float) degrees).scale(size).pivot(0, 0.55f, 0);
	}

	@Override
	protected boolean step(int age) {
		if (age == 0) {
			begins();
		}
		toll(age);
		for (Mob mob : mobs) {
			if (!mob.isAlive() || mob.isRemoved() || mob.level() != level) {
				continue;
			}
			if (calm.isCalm(mob.getUUID(), age)) {
				forget(mob);
				if (age == 3 || age == 40) {
					goHome(mob);
				}
				if (age % 12 == 0) {
					level.sendParticles(ParticleTypes.WAX_ON, mob.getX(), mob.getY() + mob.getBbHeight() + 0.3, mob.getZ(), 3, 0.25, 0.1, 0.25, 0.5);
				}
			} else {
				widen(mob);
			}
		}
		return calm.goesOn(age) || age < SWINGS;
	}

	private void begins() {
		int signs = 0;
		for (Mob mob : mobs) {
			forget(mob);
			narrow(mob);
			if (signs++ < SIGNS) {
				City.shout(level, mob.position().add(0, mob.getBbHeight() + 0.5, 0), "&7Closed", 0.95f, 30);
			}
		}
		City.tell(owner, mobs.size() == 1 ? "&fOne creature calls it a day." : "&e" + mobs.size() + " &fcreatures call it a day.");
	}

	private void toll(int age) {
		if (age == 1) {
			scene.tween(bell, Parts.own(swung(28, 1.7f)), 3);
		} else if (age >= 4 && age < SWINGS && age % 5 == 4) {
			boolean left = age % 10 == 4;
			scene.tween(bell, Parts.own(swung(left ? -34 : 34, 1.7f)), 5);
			Vec3 at = owner.position();
			Sfx.play(level, at.add(0, 2.5, 0), SoundEvents.BELL_BLOCK, 1.6f, left ? 0.9f : 1.05f);
			if (age < 20) {
				Fx.ring(level, at.add(0, 0.15, 0), NEAR, GOLD, 14, "ring_double");
				Viewers.ring(level, at.add(0, 0.3, 0), 3 + age * 0.4, Viewers.dust(GOLD, 1.3f), 34);
			}
			if (age == 4) {
				Sfx.play(level, at, SoundEvents.BELL_RESONATE, 0.8f, 1.1f);
			}
			level.sendParticles(ParticleTypes.NOTE, owner.getX(), owner.getY() + 2.6, owner.getZ(), 2, 0.5, 0.2, 0.5, 1);
		} else if (age == SWINGS) {
			scene.tween(bell, Parts.own(swung(0, 0.02f)), 6);
		}
	}

	/** Whatever it had in mind is gone. It may think of it again in the next tick and forgets it again. */
	private static void forget(Mob mob) {
		LivingEntity target = mob.getTarget();
		if (mob instanceof Warden warden && target != null) {
			warden.clearAnger(target);
		}
		if (mob instanceof NeutralMob neutral) {
			neutral.stopBeingAngry();
		}
		mob.getBrain().eraseMemory(MemoryModuleType.ATTACK_TARGET);
		mob.getBrain().eraseMemory(MemoryModuleType.ANGRY_AT);
		if (target != null) {
			mob.setTarget(null);
		}
		mob.setAggressive(false);
	}

	private static void narrow(Mob mob) {
		AttributeInstance range = mob.getAttribute(Attributes.FOLLOW_RANGE);
		if (range != null) {
			range.addOrUpdateTransientModifier(new AttributeModifier(HOME, BLIND, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL));
		}
	}

	private static void widen(Mob mob) {
		AttributeInstance range = mob.getAttribute(Attributes.FOLLOW_RANGE);
		if (range != null) {
			range.removeModifier(HOME);
		}
	}

	/** Turns it round and lets it walk away. It needs its eyes for that, so it gets them back for the moment of choosing a way. */
	private void goHome(Mob mob) {
		if (mob instanceof PathfinderMob walker && !City.isBoss(mob)) {
			widen(mob);
			Vec3 to = DefaultRandomPos.getPosAway(walker, 14, 6, owner.position());
			if (to != null) {
				walker.getNavigation().moveTo(to.x, to.y, to.z, 0.9);
			}
			narrow(mob);
		}
	}

	@Override
	protected void end(boolean cut) {
		mobs.forEach(ClosingBell::widen);
		scene.stop();
	}
}

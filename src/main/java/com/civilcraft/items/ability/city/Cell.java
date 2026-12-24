package com.civilcraft.items.ability.city;

import com.civilcraft.core.Ids;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.List;
import net.minecraft.core.Holder;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.phys.Vec3;

/**
 * A glass cell round one creature: two halves that snap shut on it, cut to its size. While it stands the creature stays on its spot. What
 * holds it is never saved with it, so nothing can come out of a crash with its feet nailed down.
 */
final class Cell {
	static final int GLASS = 0x8FE0C0;
	private static final Identifier HOLD = Ids.of("visitors_pass");
	private static final List<Holder<Attribute>> STILL = List.of(Attributes.MOVEMENT_SPEED, Attributes.FLYING_SPEED, Attributes.JUMP_STRENGTH, Attributes.GRAVITY);
	private static final int OPEN = 2;
	private static final int SHUT = 5;

	final LivingEntity guest;
	private final ServerLevel level;
	private final Vec3 spot;
	private final float yaw;
	private final float wide;
	private final float high;
	private final Scene scene;
	private final ItemDisplayElement[] halves = new ItemDisplayElement[2];

	/** {@code from} is where the lock came from: the seam and the lock are on that side. */
	Cell(LivingEntity guest, Vec3 from) {
		this.guest = guest;
		level = (ServerLevel) guest.level();
		spot = guest.position();
		Vec3 way = from.subtract(spot);
		yaw = (float) Math.toDegrees(Math.atan2(way.x, way.z));
		wide = Math.max(1.1f, guest.getBbWidth() + 0.5f);
		high = Math.max(1.1f, guest.getBbHeight() + 0.4f);
		guest.stopRiding();
		for (Holder<Attribute> attribute : STILL) {
			add(attribute, -1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL);
		}
		add(Attributes.KNOCKBACK_RESISTANCE, 1, AttributeModifier.Operation.ADD_VALUE);
		scene = Scene.at(level, spot).budget(SceneVfx.Kind.ESSENTIAL, 2).javaOnly();
		for (int i = 0; i < 2; i++) {
			halves[i] = scene.add(Displays.viewRange(Parts.lit("cell_half", half(i, 1.1, 35, 0.3f)), 1f));
		}
		scene.start();
		Sfx.play(level, spot, SoundEvents.VAULT_OPEN_SHUTTER, 1f, 1.2f);
	}

	private void add(Holder<Attribute> attribute, double amount, AttributeModifier.Operation operation) {
		AttributeInstance instance = guest.getAttribute(attribute);
		if (instance != null) {
			instance.addOrUpdateTransientModifier(new AttributeModifier(HOLD, amount, operation));
		}
	}

	/** One of the halves, {@code gap} blocks away from the seam and swung back by {@code swing} degrees. */
	private Xf half(int side, double gap, float swing, float size) {
		double turn = Math.toRadians(yaw + side * 180);
		return Xf.at(Math.cos(turn) * gap, high / 2 - 0.05, -Math.sin(turn) * gap).rotY(yaw + side * 180).rotZ(-swing).scale(wide * size, high * size, wide * size);
	}

	/** Where the lock hangs: on the seam, at the height of a hand. */
	Vec3 seam() {
		double turn = Math.toRadians(yaw);
		return spot.add(Math.sin(turn) * (wide / 2 + 0.14), Math.min(high * 0.5, 1.1), Math.cos(turn) * (wide / 2 + 0.14));
	}

	float yaw() {
		return yaw;
	}

	boolean holds() {
		return guest.isAlive() && !guest.isRemoved() && guest.level() == level;
	}

	/** One tick with the creature inside. {@code left} ticks from now the door opens. */
	void keep(int age, int left) {
		if (guest.position().distanceToSqr(spot) > 1e-6) {
			guest.setPos(spot);
		}
		guest.setDeltaMovement(Vec3.ZERO);
		guest.resetFallDistance();
		if (guest instanceof Mob mob) {
			mob.getNavigation().stop();
		}
		if (guest instanceof Creeper creeper) {
			// It would go off in there. It has to wait like everybody else.
			creeper.setSwellDir(-1);
		}
		if (age == 1) {
			tween(0.55, 14, 1, OPEN);
		} else if (age == 1 + OPEN) {
			tween(0, 0, 1, SHUT - OPEN);
		} else if (age == SHUT) {
			Vec3 middle = spot.add(0, high / 2, 0);
			Sfx.play(level, middle, SoundEvents.VAULT_CLOSE_SHUTTER, 1.2f, 1.1f);
			Sfx.play(level, middle, City.sound("block.glass.place"), 1.2f, 0.8f);
			Sfx.play(level, middle, SoundEvents.IRON_TRAPDOOR_CLOSE, 1f, 1.2f);
			Fx.ring(level, spot.add(0, 0.1, 0), wide, GLASS, 10);
			level.sendParticles(ParticleTypes.WAX_ON, middle.x, middle.y, middle.z, 14, wide / 2, high / 2, wide / 2, 1);
		} else if (left < 24 && left > 0 && age % 4 == 0) {
			// It is about to open and says so.
			tween(0, age % 8 == 0 ? 2.2f : -2.2f, 1, 3);
			Sfx.play(level, spot, City.sound("block.glass.hit"), 0.7f, 1.4f);
		}
		if (age % 6 == 0) {
			edges();
		}
	}

	private void tween(double gap, float swing, float size, int ticks) {
		for (int i = 0; i < 2; i++) {
			scene.tween(halves[i], half(i, gap, swing, size), ticks);
		}
	}

	/** The cell for Bedrock, drawn along its edges. */
	private void edges() {
		if (Viewers.bedrockNear(level, spot).isEmpty()) {
			return;
		}
		ParticleOptions dust = Viewers.dust(GLASS, 0.9f);
		for (int i = 0; i < 4; i++) {
			Vec3 a = corner(i), b = corner(i + 1);
			Viewers.line(level, a, a.add(0, high, 0), dust, 0.3);
			Viewers.line(level, a, b, dust, 0.3);
			Viewers.line(level, a.add(0, high, 0), b.add(0, high, 0), dust, 0.3);
		}
	}

	private Vec3 corner(int i) {
		double turn = Math.toRadians(yaw + 45 + i * 90), far = wide / Math.sqrt(2);
		return spot.add(Math.sin(turn) * far, 0, Math.cos(turn) * far);
	}

	/** Lets the creature go and folds the glass away. */
	void open(boolean quietly) {
		for (Holder<Attribute> attribute : STILL) {
			remove(attribute);
		}
		remove(Attributes.KNOCKBACK_RESISTANCE);
		if (scene.isEnded()) {
			return;
		}
		if (quietly) {
			scene.stop();
			return;
		}
		tween(1.3, 60, 0.02f, 8);
		scene.lifetime(scene.age() + 10);
		Vec3 middle = spot.add(0, high / 2, 0);
		Sfx.play(level, middle, SoundEvents.VAULT_OPEN_SHUTTER, 1f, 1.3f);
		Sfx.play(level, middle, City.sound("block.glass.break"), 0.6f, 1.3f);
		Fx.burst(level, middle, wide, GLASS, 8, 14, "spark");
	}

	private void remove(Holder<Attribute> attribute) {
		AttributeInstance instance = guest.getAttribute(attribute);
		if (instance != null) {
			instance.removeModifier(HOLD);
		}
	}
}

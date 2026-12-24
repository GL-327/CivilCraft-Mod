package com.civilcraft.items.ability.city;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Second Wind: a small flag that remembers where its owner stood and how they were. They can go back to it once. */
final class SecondWind extends Act {
	private static final int BLUE = 0x3F74E8;
	private static final int WHITE = 0xF2F5FF;
	private static final int UP = 5;
	private static final int BEAT = 4;
	/** The pole beside the feet, so that nobody stands in it. */
	private static final double BESIDE = 0.42;
	private static final float POLE = 1.5f;
	private static final float CLOTH = 0.86f;
	/** How wide a strip of cloth is and how high its middle hangs, in blocks. */
	private static final double STRIP = 6.2 / 16 * CLOTH;
	private static final double HIGH = 1.36;

	private final Vec3 spot;
	private final float yaw;
	private final float pitch;
	private final float health;
	private final Vec3 foot;
	private final Scene scene;
	private final Scene words;
	private final ItemDisplayElement pole;
	private final ItemDisplayElement[] cloth = new ItemDisplayElement[Comeback.STRIPS];
	private final TextDisplayElement clock;
	private boolean used;

	private SecondWind(ServerPlayer owner) {
		super(owner);
		spot = owner.position();
		yaw = owner.getYRot();
		pitch = owner.getXRot();
		health = owner.getHealth();
		foot = spot.add(Vec3.directionFromRotation(0, yaw + 90).scale(BESIDE));
		scene = Scene.at(level, foot).budget(SceneVfx.Kind.ESSENTIAL, 1 + Comeback.STRIPS).javaOnly();
		pole = scene.add(Displays.viewRange(Parts.shaded("flag_pole", Xf.at(0, 1.3, 0).scale(POLE)), 1f));
		scene.start();
		clock = Displays.billboard(Displays.fullBright(Displays.text(time(0), Xf.at(0, 2.25, 0).scale(0.02f))), Display.BillboardConstraints.CENTER);
		clock.setBackground(0);
		clock.setShadow(true);
		words = Scene.at(level, foot).budget(SceneVfx.Kind.ESSENTIAL, 1);
		words.add(Displays.viewRange(clock, 0.6f));
		words.at(UP + 1, () -> words.tween(clock, Xf.at(0, 2.25, 0).scale(1.1f), 4));
		words.start();
	}

	static boolean plant(AbilityUse use) {
		ServerPlayer player = use.player();
		if (Act.of(player, SecondWind.class) != null) {
			return false;
		}
		if (player.isPassenger() || !player.onGround()) {
			return City.refuse(player, "Stand on the ground to plant it.");
		}
		new SecondWind(player).begin();
		City.tell(player, "&fUse it again within &e20s &fto come back here.");
		return true;
	}

	/** Coming back is part of what planting the flag has cost, so it asks for neither mana nor time. Null when no flag is up. */
	static @Nullable InteractionResult click(ServerPlayer player) {
		SecondWind flag = Act.of(player, SecondWind.class);
		return flag == null ? null : flag.comeBack() ? InteractionResult.SUCCESS_SERVER : InteractionResult.CONSUME;
	}

	/** Brings its owner back. False when there is no room for them any more, and then it stays where it is. */
	boolean comeBack() {
		level.getChunkAt(BlockPos.containing(spot));
		if (!Seat.fits(owner, spot) || !Seat.isFirm(level, spot)) {
			return City.refuse(owner, "There is no room at the flag any more.");
		}
		Vec3 from = owner.position().add(0, 1, 0), to = spot.add(0, 1, 0);
		Fx.afterimage(owner, BLUE, 12);
		Fx.burst(level, from, 1.4, WHITE, 8, 14, "wisp");
		level.sendParticles(ParticleTypes.GUST, from.x, from.y, from.z, 1, 0, 0, 0, 0);
		Sfx.play(level, from, SoundEvents.BREEZE_WIND_CHARGE_BURST.value(), 0.9f, 1.2f);
		Vec3 way = to.subtract(from);
		if (way.length() < 48) {
			Sfx.line(level, from, to, ParticleTypes.CLOUD, 0.8);
			Sfx.line(level, from, to, Viewers.dust(BLUE, 1.1f), 0.6);
		}
		owner.stopRiding();
		owner.teleportTo(level, spot.x, spot.y, spot.z, Set.of(), yaw, pitch, true);
		owner.setDeltaMovement(Vec3.ZERO);
		owner.resetFallDistance();
		float before = owner.getHealth();
		owner.setHealth(Comeback.health(before, health, owner.getMaxHealth()));
		boolean healed = owner.getHealth() > before + 0.01f;
		City.tell(owner, healed ? "&aBack at the flag, with the health you had there." : "&aBack at the flag.");
		used = true;
		Clicks.spent(owner, City.FLAG);
		finish(false);
		return true;
	}

	@Override
	protected boolean step(int age) {
		if (age >= Comeback.STANDS) {
			City.tell(owner, "&7The flag has come down.");
			return false;
		}
		if (age == 1) {
			scene.tween(pole, Xf.at(0, 0, 0).scale(POLE), 3);
			Sfx.play(level, foot, SoundEvents.TRIDENT_THROW.value(), 0.4f, 1.6f);
		} else if (age == 4) {
			Sfx.play(level, foot, City.sound("block.wood.place"), 1f, 0.8f);
			Sfx.play(level, foot, City.sound("block.rooted_dirt.place"), 1f, 0.8f);
			level.sendParticles(ParticleTypes.DUST_PLUME, foot.x, foot.y + 0.1, foot.z, 10, 0.2, 0.02, 0.2, 0.05);
			Fx.ring(level, foot.add(0, 0.05, 0), 1.6, BLUE, 12);
		} else if (age == UP) {
			for (int i = 0; i < cloth.length; i++) {
				cloth[i] = scene.add(Displays.viewRange(Parts.shaded("flag_cloth_" + i, strip(i, age, 0.05f)), 1f));
			}
			Sfx.play(level, foot, SoundEvents.ARMOR_EQUIP_LEATHER.value(), 1.2f, 0.8f);
		}
		if (age > UP && (age - UP - 1) % BEAT == 0) {
			for (int i = 0; i < cloth.length; i++) {
				scene.tween(cloth[i], strip(i, age + BEAT, 1), BEAT);
			}
		}
		if (age % 20 == 0) {
			clock.setText(time(age));
			words.touch();
			if (Comeback.seconds(age) <= 5) {
				Sfx.playTo(owner, SoundEvents.NOTE_BLOCK_HAT.value(), 0.7f, 1f);
			}
		}
		if (age % 6 == 0) {
			Viewers.line(level, foot, foot.add(0, 1.9, 0), Viewers.dust(WHITE, 0.7f), 0.2);
			Vec3 out = Vec3.directionFromRotation(0, yaw + 90);
			for (int i = 0; i < 3; i++) {
				Viewers.line(level, foot.add(0, 1.8 - i * 0.3, 0), foot.add(out.scale(0.9)).add(0, 1.8 - i * 0.3, 0), Viewers.dust(BLUE, 0.9f), 0.2);
			}
		}
		return true;
	}

	private static Component time(int age) {
		int left = Comeback.seconds(age);
		return Txt.of((left <= 5 ? "&c" : "&f") + left + "s");
	}

	/** A strip of the cloth: it hangs on the end of the one before and the first hangs on the pole. */
	private Xf strip(int index, int age, float out) {
		// Away from the player, so that they see the whole flag.
		double turn = -yaw - 180, x = 0, z = 0;
		Xf xf = null;
		for (int i = 0; i <= index; i++) {
			Comeback.Strip strip = Comeback.strip(i, age);
			double a = Math.toRadians(turn + strip.swing());
			xf = Xf.at(x, HIGH - strip.drop(), z).rotY((float) (turn + strip.swing())).scale(CLOTH * Math.max(0.05f, out), CLOTH, CLOTH);
			x += Math.cos(a) * STRIP * out;
			z -= Math.sin(a) * STRIP * out;
		}
		return xf;
	}

	@Override
	protected void end(boolean cut) {
		words.stop();
		if (scene.isEnded()) {
			return;
		}
		if (used) {
			Vec3 middle = spot.add(0, 1, 0);
			Fx.ring(level, spot.add(0, 0.1, 0), 2.4, BLUE, 14);
			Fx.burst(level, middle, 1.8, WHITE, 10, 18, "wisp");
			level.sendParticles(ParticleTypes.GUST, middle.x, middle.y, middle.z, 1, 0, 0, 0, 0);
			Sfx.play(level, middle, SoundEvents.BREEZE_LAND, 1f, 1f);
			Sfx.risingChime(level, middle, 4, 2, 1.2f);
			Viewers.ring(level, spot.add(0, 0.2, 0), 1.6, Viewers.dust(BLUE, 1.3f), 20);
		} else {
			Sfx.play(level, foot, City.sound("block.wood.break"), 0.8f, 1f);
		}
		scene.tween(pole, Xf.at(0, used ? 1.6 : 0.2, 0).rotY(200).scale(0.02f), 8);
		for (ItemDisplayElement strip : cloth) {
			if (strip != null) {
				scene.tween(strip, Xf.at(0, used ? 2.6 : 0.4, 0).rotY(200).scale(0.02f), 8);
			}
		}
		scene.lifetime(scene.age() + 10);
	}
}

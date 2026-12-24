package com.civilcraft.items.ability.finds;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.slayer.Gear;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** Keeper's Wick: the lamp of a lighthouse without the house. Two beams go round its owner and what they pass over shows through walls. */
final class Lamp extends Act {
	static final int BURNS = 240;
	/** Degrees in a tick, so that each of the two beams is round again after two seconds. */
	static final int SWEEP = 9;
	static final double FAR = 48;
	/** One beam has gone by and the other has just been there when a mark goes out. */
	private static final int STAYS = 180 / SWEEP + 4;
	private static final int MOST = 60;
	private static final int LIGHT = 0xFFE3A0;
	private static final float LONG = 13;
	private static final double HIGH = 1.35;

	private final Map<LivingEntity, Mark> marks = new HashMap<>();
	private final Scene scene;
	private final ItemDisplayElement[] beams = new ItemDisplayElement[2];
	private final ItemDisplayElement[] cores = new ItemDisplayElement[2];
	private List<LivingEntity> near = List.of();

	private Lamp(ServerPlayer owner) {
		super(owner);
		scene = Scene.on(owner).budget(SceneVfx.Kind.ESSENTIAL, 4);
		for (int i = 0; i < 2; i++) {
			beams[i] = scene.add(ray("tube8_aurora", LIGHT, i * 180, 0.05f));
			cores[i] = scene.add(ray("tube8_beam_core", 0xFFF6DC, i * 180, 0.02f));
		}
		scene.start();
	}

	static boolean light(AbilityUse use) {
		ServerPlayer player = use.player();
		Lamp old = Act.of(player, Lamp.class);
		if (old != null) {
			old.finish(false);
		}
		new Lamp(player).begin();
		Sfx.play(use.level(), player.position(), SoundEvents.FIRECHARGE_USE, 0.5f, 1.4f);
		Sfx.play(use.level(), player.position(), SoundEvents.BEACON_ACTIVATE, 0.6f, 1.6f);
		return true;
	}

	private static ItemDisplayElement ray(String sprite, int rgb, float heading, float wide) {
		return Displays.viewRange(Displays.fullBright(Displays.item(Fx.stack(sprite, rgb), pose(heading, wide))), 1.2f);
	}

	private static Xf pose(float heading, float wide) {
		return Xf.at(0, HIGH, 0).rotY(heading).move(0, 0, LONG / 2 + 0.6).rotX(90).scale(wide, LONG, wide);
	}

	/** Which way something lies, in degrees from south towards east, which is also how the beams are turned. */
	static double heading(double dx, double dz) {
		return Math.toDegrees(Math.atan2(dx, dz));
	}

	/** Whether one of the two beams goes over this heading on its way from {@code from} to {@code from + SWEEP}. */
	static boolean passes(double from, double heading) {
		double ahead = (heading - from) % 180;
		return (ahead < 0 ? ahead + 180 : ahead) < SWEEP;
	}

	@Override
	protected boolean step(int age) {
		if (age % 10 == 0) {
			near = Gear.nearby(level, owner.position(), FAR, Gear.enemies(owner));
		}
		int from = age * SWEEP;
		for (LivingEntity creature : near) {
			if (creature.isAlive() && marks.size() < MOST && passes(from, heading(creature.getX() - owner.getX(), creature.getZ() - owner.getZ()))) {
				marks.computeIfAbsent(creature, Mark::new).until = age + STAYS;
			}
		}
		marks.values().removeIf(mark -> !mark.shows(age));
		if (age % 2 == 0) {
			float wide = age > BURNS - 12 ? 0.02f : 1;
			for (int i = 0; i < 2; i++) {
				float heading = from + 2 * SWEEP + i * 180;
				scene.tween(beams[i], pose(heading, 0.9f * wide), 2);
				scene.tween(cores[i], pose(heading, 0.3f * wide), 2);
			}
			flicker(from);
		}
		if (age % 20 == 0) {
			Sfx.playTo(owner, SoundEvents.BEACON_AMBIENT, 0.5f, 1.9f);
		}
		if (age == 0) {
			City.tell(owner, "&fThe lamp is lit. &7What it passes over shows.");
		}
		return age < BURNS;
	}

	/** The beams for those who see no displays. */
	private void flicker(int from) {
		Vec3 eye = owner.position().add(0, HIGH, 0);
		for (int i = 0; i < 2; i++) {
			double turn = Math.toRadians(from + i * 180);
			Viewers.line(level, eye, eye.add(Math.sin(turn) * 8, 0, Math.cos(turn) * 8), Viewers.dust(LIGHT, 1.2f), 0.8);
		}
	}

	@Override
	protected void end(boolean cut) {
		marks.values().forEach(mark -> mark.sign.close());
		marks.clear();
		scene.stop();
		if (!cut) {
			Sfx.play(level, owner.position(), SoundEvents.CANDLE_EXTINGUISH, 1f, 0.8f);
		}
	}

	/** The sign over one creature. Only the keeper of the lamp sees it. */
	private final class Mark {
		private final LivingEntity creature;
		private final OnlyFor sign;
		private final TextDisplayElement words;
		private int until;
		private int age;

		private Mark(LivingEntity creature) {
			this.creature = creature;
			sign = new OnlyFor(owner, over());
			words = Displays.billboard(Displays.fullBright(Displays.text(text(), size())), Display.BillboardConstraints.CENTER);
			words.setBackground(0);
			words.setSeeThrough(true);
			words.setShadow(true);
			words.setTeleportDuration(3);
			sign.add(Displays.viewRange(words, 4));
			sign.show();
		}

		private boolean shows(int now) {
			if (now >= until || !creature.isAlive() || creature.isRemoved() || creature.level() != level) {
				sign.close();
				return false;
			}
			if (age % 2 == 0) {
				sign.moveTo(over());
			}
			if (age % 10 == 5) {
				words.setText(text());
				Displays.tween(words, size(), 5);
			}
			if (age % 10 == 0 && Viewers.bedrock(owner)) {
				Vec3 at = over();
				level.sendParticles(owner, Viewers.dust(0xFF4A3A, 2.2f), true, true, at.x, at.y, at.z, 3, 0.1, 0.3, 0.1, 0);
			}
			age++;
			sign.tick();
			return true;
		}

		private Vec3 over() {
			return creature.position().add(0, creature.getBbHeight() * 0.6, 0);
		}

		private net.minecraft.network.chat.Component text() {
			return Txt.of((City.isBoss(creature) ? "&6" : "&c") + "◆\n&f" + Math.round(creature.distanceTo(owner)));
		}

		/** The further off it is the larger it is drawn, so that it reads the same from everywhere. */
		private Xf size() {
			return Xf.identity().scale((float) Math.clamp(creature.distanceTo(owner) / 9, 0.9, 5));
		}
	}
}

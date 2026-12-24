package com.civilcraft.tutorial;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.SimpleEntityElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The tutorial's bounty: a stack of paper that only its player can see and hit. It is not an entity. It is displays and a hit box
 * sent to one player, so nobody else sees it and nothing in the world can be hurt by it. It does no harm and falls in a few hits. A
 * Bedrock client does not draw the paper, so there it is a white figure of the same name. A tap that the client takes for a use and
 * not for a hit counts as a hit too, since a phone has one finger for both.
 */
final class TutorialBoss {
	static final int HEALTH = 6;
	/** Ticks between hits that count, a little under a full swing. */
	static final int GAP = 8;
	private static final int PULSE = 60;

	private final ServerPlayer player;
	private final PrivateScene scene;
	private final ItemDisplayElement body;
	private final TextDisplayElement bar;
	private final @Nullable SimpleEntityElement figure;
	private final Runnable onDown;
	private int health = HEALTH;
	private long lastHit;
	private int age;
	private boolean down;

	TutorialBoss(ServerPlayer player, Vec3 at, boolean bedrock, Runnable onDown) {
		this.player = player;
		this.onDown = onDown;
		scene = new PrivateScene(player, at);
		body = Displays.fullBright(Displays.item(new ItemStack(Items.PAPER), Xf.at(0, 0, 0).scale(2.2f)));
		body.setViewRange(1f);
		scene.add(body, 0, 1.3, 0);
		bar = Displays.fullBright(Displays.text(label(), Xf.at(0, 0, 0).scale(2f)));
		Displays.billboard(bar, Display.BillboardConstraints.CENTER);
		bar.setBackground(0);
		bar.setViewRange(1f);
		scene.add(bar, 0, 2.7, 0);
		figure = bedrock ? scene.add(Phantom.creature(EntityTypes.SNOW_GOLEM, name(), this::hit), 0, 0, 0) : null;
		Clickable.attach(scene.holder(), 1.6f, 2.2f, this::hit);
	}

	/** For the plate over the figure: the name and the hits left, in letters every client has. */
	private net.minecraft.network.chat.Component name() {
		return Txt.of("&dThe Overdue Form &f" + health + "&7/" + HEALTH);
	}

	private net.minecraft.network.chat.Component label() {
		return Txt.of("&dThe Overdue Form\n").copy().append(Txt.bar(health / (double) HEALTH, 10, 0xFF5555, 0x444444));
	}

	private void hit(ServerPlayer by, boolean attack) {
		if (down || !by.getUUID().equals(player.getUUID()) || Tasks.tick() - lastHit < GAP) {
			return;
		}
		lastHit = Tasks.tick();
		health--;
		Vec3 at = scene.origin().add(0, 1.3, 0);
		player.level().sendParticles(player, ParticleTypes.CRIT, false, false, at.x, at.y, at.z, 12, 0.4, 0.4, 0.4, 0.2);
		Sfx.playTo(player, SoundEvents.BEACON_POWER_SELECT, 0.8f, 1.5f);
		Displays.tween(body, Xf.at(0, 0, 0).scale(1.7f).rotZ(health % 2 == 0 ? 12 : -12), 2);
		bar.setText(label());
		if (figure != null) {
			figure.setCustomName(name());
		}
		if (health <= 0) {
			down = true;
			player.level().sendParticles(player, ParticleTypes.HAPPY_VILLAGER, false, false, at.x, at.y, at.z, 30, 0.6, 0.6, 0.6, 0.1);
			Sfx.playTo(player, SoundEvents.PLAYER_LEVELUP, 0.8f, 1.1f);
			scene.destroy();
			onDown.run();
			return;
		}
		scene.push();
	}

	/** Called every few ticks. The form sways and now and then rings the ground, which does nothing. */
	void tick(int ticks) {
		if (down || !scene.alive()) {
			return;
		}
		scene.attach();
		age += ticks;
		if (age % 10 < ticks) {
			Displays.tween(body, Xf.at(0, 0, 0).scale(2.2f).rotZ(age % 20 < 10 ? 6 : -6), 10);
		}
		if (age % PULSE < ticks) {
			Vec3 at = scene.origin();
			for (int i = 0; i < 16; i++) {
				double a = Math.PI * 2 * i / 16;
				player.level().sendParticles(player, ParticleTypes.CLOUD, false, false, at.x + Math.cos(a) * 1.8, at.y + 0.2, at.z + Math.sin(a) * 1.8, 1, 0, 0, 0, 0);
			}
		}
		scene.push();
	}

	boolean alive() {
		return !down && scene.alive();
	}

	void stop() {
		down = true;
		scene.destroy();
	}
}

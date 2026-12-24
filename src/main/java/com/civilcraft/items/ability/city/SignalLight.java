package com.civilcraft.items.ability.city;

import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.ElementHolder;
import eu.pb4.polymer.virtualentity.api.attachment.ManualAttachment;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.Display;
import net.minecraft.world.phys.Vec3;

/** The light of the Party Line as one player sees it, with the name over it and their own way to it. Nobody else is sent any of it. */
final class SignalLight {
	private static final float HIGH = 56;
	private static final float WIDE = 1.1f;
	private static final int GROWS = 6;
	private static final int TURN = 4;
	/** Dots of the pillar for Bedrock and how far they are apart. */
	private static final int DOTS = 22;
	private static final double APART = 1.1;

	final ServerPlayer viewer;
	private final ServerLevel level;
	private final Vec3 at;
	private final Component name;
	private final int rgb;
	private final ElementHolder holder;
	private final ItemDisplayElement outer;
	private final ItemDisplayElement inner;
	private final ItemDisplayElement ring;
	private final TextDisplayElement words;
	private Vec3 drawn;
	private FarLight.Spot spot;
	private int age;

	SignalLight(ServerPlayer viewer, ServerLevel level, Vec3 at, String name, int rgb) {
		this.viewer = viewer;
		this.level = level;
		this.at = at;
		this.rgb = rgb;
		this.name = Component.literal(name).withStyle(style -> style.withColor(rgb).withBold(true));
		holder = new ElementHolder() {
			@Override
			public boolean startWatching(ServerGamePacketListenerImpl listener) {
				return listener.getPlayer() == viewer && super.startWatching(listener);
			}
		};
		look();
		outer = part("cross_aurora", rgb, column(0, 0.02f));
		inner = part("cross_beam_core", pale(rgb), column(0, 0.02f));
		ring = part("target_ring", rgb, flat(0, 0.02f));
		words = Displays.billboard(Displays.fullBright(Displays.text(text(), over(0.05f))), Display.BillboardConstraints.CENTER);
		words.setBackground(0x60000000);
		words.setSeeThrough(true);
		words.setLineWidth(400);
		words.setTeleportDuration(Seat.GLIDE);
		holder.addElement(Displays.viewRange(words, 4));
		new ManualAttachment(holder, level, () -> drawn);
		holder.startWatching(viewer.connection);
	}

	private ItemDisplayElement part(String sprite, int colour, Xf xf) {
		ItemDisplayElement part = Displays.viewRange(Displays.fullBright(Displays.item(Fx.stack(sprite, colour), xf)), 4);
		part.setTeleportDuration(Seat.GLIDE);
		return holder.addElement(part);
	}

	private static int pale(int rgb) {
		return (rgb >> 1 & 0x7F7F7F) + 0x808080;
	}

	private static Xf column(float turn, float wide) {
		return Xf.at(0, HIGH / 2, 0).rotY(turn).scale(wide, HIGH, wide);
	}

	private static Xf flat(float turn, float size) {
		return Xf.at(0, 0.06, 0).rotY(turn).rotX(90).scale(size);
	}

	private Xf over(float size) {
		double words = spot.words();
		return Xf.at(0, 2.1 + words * 0.35, 0).scale((float) words * 1.1f * size);
	}

	private Component text() {
		return Component.empty().append(name).append(Txt.of(spot.blocks() < 4 ? "\n&fright here" : "\n&f" + spot.blocks() + " blocks"));
	}

	private void look() {
		Vec3 eye = viewer.getEyePosition();
		spot = FarLight.seenFrom(eye.x, eye.y, eye.z, at.x, at.y, at.z);
		drawn = new Vec3(spot.x(), spot.y(), spot.z());
	}

	/** One tick: it turns, it stays in its direction when it is far off and it counts how far that is. */
	void shine() {
		if (age % 2 == 0) {
			look();
		}
		if (age == 1) {
			show(GROWS, 1);
		} else if (age > GROWS && age % TURN == 0) {
			show(TURN, 1);
		}
		if (age % 10 == 0) {
			words.setText(text());
			if (Viewers.bedrock(viewer)) {
				dots(age / 10 % 2 * APART / 2);
			}
		}
		age++;
		holder.tick();
	}

	private void show(int ticks, float out) {
		float turn = age * 5;
		move(outer, column(turn, WIDE * 1.5f * out), ticks);
		move(inner, column(-turn * 1.6f, WIDE * out), ticks);
		// Only where it really stands is there a ground to lie on.
		move(ring, flat(turn, spot.moved() ? 0.01f : 2.6f * out), ticks);
		move(words, over(Math.max(0.05f, out)), ticks);
	}

	private static void move(DisplayElement part, Xf to, int ticks) {
		Displays.tween(part, to, ticks);
	}

	/** The pillar for those who see no displays. */
	private void dots(double from) {
		ParticleOptions dust = Viewers.dust(rgb, 2.4f);
		for (int i = 0; i < DOTS; i++) {
			level.sendParticles(viewer, dust, true, true, drawn.x, drawn.y + from + i * APART, drawn.z, 1, 0.03, 0.1, 0.03, 0);
		}
	}

	/** It narrows for the last few ticks. */
	void fade(int ticks) {
		show(ticks, 0.01f);
		holder.tick();
	}

	void close() {
		holder.destroy();
	}
}

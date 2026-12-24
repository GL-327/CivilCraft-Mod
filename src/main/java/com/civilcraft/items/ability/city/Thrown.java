package com.civilcraft.items.ability.city;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.function.UnaryOperator;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

/** One of the goods on its way through the air. The thing itself stays in its owner's pack and is only drawn where it flies. */
final class Thrown {
	private static final int HOMING = 10;

	private final ServerPlayer owner;
	private final ServerLevel level;
	private final Away away;
	private final Vec3 origin;
	private final int dust;
	final Scene scene;
	private final ItemDisplayElement element;
	private Vec3 at;
	private Vec3 turned = Vec3.ZERO;
	private int homing = -1;

	/** {@code pose} turns and sizes the thing where it starts. {@code dust} is its colour for those who see no displays. */
	Thrown(ServerPlayer owner, ItemStack stack, String id, Vec3 from, UnaryOperator<Xf> pose, int dust) {
		this.owner = owner;
		this.level = owner.level();
		this.dust = dust;
		away = new Away(owner, stack);
		origin = from;
		at = from;
		scene = Scene.at(level, from).budget(SceneVfx.Kind.ESSENTIAL, 1).javaOnly();
		element = scene.add(Displays.viewRange(Parts.thing(id, pose.apply(Xf.identity())), 1f));
		scene.start();
	}

	Vec3 at() {
		return at;
	}

	/** Goes on to a place within {@code ticks}. */
	void to(Vec3 place, UnaryOperator<Xf> pose, int ticks) {
		Viewers.line(level, at, place, Viewers.dust(dust, 1.1f), 0.3);
		at = place;
		scene.tween(element, Parts.own(pose.apply(Xf.at(place.subtract(origin)))), ticks);
	}

	/** One tick of the way back to the hand, spinning. Returns true once it is there. */
	boolean comesHome(float size) {
		if (homing < 0) {
			homing = 0;
			turned = at;
			Sfx.play(level, at, SoundEvents.TRIDENT_RETURN, 0.5f, 1.5f);
		}
		homing++;
		double k = homing / (double) HOMING;
		if (k > 1) {
			back();
			Sfx.play(level, owner.position(), SoundEvents.ITEM_PICKUP, 0.5f, 1.2f);
			return true;
		}
		Vec3 hand = owner.position().add(0, 1.1, 0).add(Vec3.directionFromRotation(0, owner.getYRot() + 55).scale(0.45));
		Vec3 next = turned.lerp(hand, k * k).add(0, Math.sin(k * Math.PI) * 0.8, 0);
		float spin = homing * 48;
		to(next, xf -> xf.rotY(spin).rotX(spin * 0.7f).scale((float) (size * (1 - 0.55 * k))), 1);
		return false;
	}

	/** It is in the hand again. */
	void back() {
		away.back();
		scene.stop();
	}
}

package com.civilcraft.world.copies.piece;

import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.world.copies.Archers;
import com.mojang.math.Transformation;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.DisplayElement;
import net.minecraft.util.Brightness;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * One of the clay archers as three displays in a {@link Scene}: legs, body and head, drawn from the same models as his blocks. He can be
 * any size, lean and look where he likes. For the few seconds something in the army moves that is not a neck.
 */
public final class ClayMan {
	private static final float RAD = (float) (Math.PI / 180);
	/** How high over the ground his neck turns, in blocks of his own. */
	private static final float NECK = Archers.HEAD_LAYER + 0.1f;

	private final Scene scene;
	private final Vec3 offset;
	private final float scale;
	private final BlockDisplayElement legs;
	private final BlockDisplayElement body;
	private final BlockDisplayElement head;

	/** He kneels {@code offset} from the middle of the scene, which is the middle of the ground under him, turned {@code yaw} degrees clockwise from west. */
	public ClayMan(Scene scene, Vec3 offset, float scale, double yaw) {
		this.scene = scene;
		this.offset = offset;
		this.scale = scale;
		this.legs = part(1);
		this.body = part(3);
		this.head = part(Archers.HEAD_LAYER);
		pose(yaw, 0, 0, yaw, 0, 0);
	}

	private BlockDisplayElement part(int layer) {
		return scene.add(Displays.block(Archers.cell(0, layer, 0, 0), com.civilcraft.vfx.Xf.identity()));
	}

	/** Gives every part of him the same light, for one too big to go by the light at his feet. */
	public ClayMan light(int block, int sky) {
		for (BlockDisplayElement part : new BlockDisplayElement[] {legs, body, head}) {
			part.setBrightness(new Brightness(block, sky));
		}
		return this;
	}

	/** How far off he is drawn, where 1 is 64 blocks. */
	public ClayMan range(float range) {
		for (BlockDisplayElement part : new BlockDisplayElement[] {legs, body, head}) {
			Displays.viewRange(part, range);
		}
		return this;
	}

	/**
	 * Moves him over {@code ticks}. He leans {@code leanX} degrees towards higher x and {@code leanZ} towards higher z from the ground up.
	 * His head looks {@code look} degrees clockwise from west and {@code up} degrees over the horizon, whatever the rest of him does.
	 */
	public void pose(double yaw, double leanX, double leanZ, double look, double up, int ticks) {
		Quaternionf lean = new Quaternionf().rotateX((float) leanZ * RAD).rotateZ((float) -leanX * RAD);
		Quaternionf whole = new Quaternionf(lean).rotateY((float) -yaw * RAD);
		move(legs, whole, new Vector3f(), new Vector3f(0.5f, -1, 0.5f), ticks);
		move(body, whole, new Vector3f(), new Vector3f(0.5f, -3, 0.5f), ticks);
		Quaternionf neck = new Quaternionf(lean).rotateY((float) -look * RAD).rotateZ((float) -up * RAD);
		move(head, neck, lean.transform(new Vector3f(0, NECK, 0)), new Vector3f(0.5f, NECK - Archers.HEAD_LAYER, 0.5f), ticks);
	}

	/** Puts the point {@code pivot} of a part's block at {@code at}, both in his own blocks. */
	private void move(DisplayElement part, Quaternionf turn, Vector3f at, Vector3f pivot, int ticks) {
		Vector3f to = turn.transform(new Vector3f(pivot)).negate().add(at).mul(scale).add((float) offset.x, (float) offset.y, (float) offset.z);
		Transformation made = new Transformation(to, turn, new Vector3f(scale, scale, scale), new Quaternionf());
		if (ticks > 0) {
			Displays.tween(part, made, ticks);
		} else {
			part.setTransformation(made);
		}
		scene.touch();
	}
}

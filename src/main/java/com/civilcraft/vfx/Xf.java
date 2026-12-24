package com.civilcraft.vfx;

import com.mojang.math.Transformation;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Display transform builder. The client composes translation * rotation * scale, so a block
 * (whose origin is a corner) needs a pivot to turn about its middle; {@link #pivot} does that
 * so callers never compensate by hand. Rotation calls chain like glRotate: the last call
 * is applied to the model first.
 */
public final class Xf {
	private static final float DEG = (float) (Math.PI / 180.0);

	private final Vector3f translation = new Vector3f();
	private final Quaternionf rotation = new Quaternionf();
	private final Vector3f scale = new Vector3f(1, 1, 1);
	private final Vector3f pivot = new Vector3f();

	private Xf() {
	}

	public static Xf identity() {
		return new Xf();
	}

	public static Xf at(double x, double y, double z) {
		Xf xf = new Xf();
		xf.translation.set((float) x, (float) y, (float) z);
		return xf;
	}

	public static Xf at(Vec3 v) {
		return at(v.x, v.y, v.z);
	}

	public Xf move(double x, double y, double z) {
		translation.add((float) x, (float) y, (float) z);
		return this;
	}

	public Xf scale(float s) {
		scale.set(s, s, s);
		return this;
	}

	public Xf scale(float x, float y, float z) {
		scale.set(x, y, z);
		return this;
	}

	public Xf rotX(float degrees) {
		rotation.rotateX(degrees * DEG);
		return this;
	}

	public Xf rotY(float degrees) {
		rotation.rotateY(degrees * DEG);
		return this;
	}

	public Xf rotZ(float degrees) {
		rotation.rotateZ(degrees * DEG);
		return this;
	}

	public Xf rotate(Quaternionf q) {
		rotation.mul(q);
		return this;
	}

	/** Replaces the rotation so the model's +Z axis points along the given direction. */
	public Xf aim(double dx, double dy, double dz) {
		float len = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
		if (len < 1e-6f) {
			rotation.identity();
			return this;
		}
		rotation.identity().rotateTo(0, 0, 1, (float) dx / len, (float) dy / len, (float) dz / len);
		return this;
	}

	/**
	 * The same for something that has a top. It turns and then tips, so its up side stays up, where the short turn of {@link #aim} rolls it
	 * over on any slope that does not go towards +Z.
	 */
	public Xf heading(double dx, double dy, double dz) {
		rotation.identity().rotateY((float) Math.atan2(dx, dz)).rotateX((float) -Math.atan2(dy, Math.hypot(dx, dz)));
		return this;
	}

	/**
	 * Model-space point (before scaling, e.g. 0.5/0.5/0.5 for the middle of a block) that ends up at the
	 * translation, so scale and rotation happen about it.
	 */
	public Xf pivot(float x, float y, float z) {
		pivot.set(x, y, z);
		return this;
	}

	public Xf centered() {
		return pivot(0.5f, 0.5f, 0.5f);
	}

	private Vector3f effectiveTranslation() {
		Vector3f shift = new Vector3f(pivot).mul(scale);
		rotation.transform(shift);
		return new Vector3f(translation).sub(shift);
	}

	public Matrix4f matrix() {
		return new Matrix4f().translation(effectiveTranslation()).rotate(rotation).scale(scale);
	}

	public Transformation build() {
		return new Transformation(effectiveTranslation(), new Quaternionf(rotation), new Vector3f(scale), new Quaternionf());
	}

	/**
	 * The transform that lays a flat block over a slanted piece of a plane: its low left corner at a place, its foot along one way and its left
	 * side up another. The game takes a matrix apart only roughly, so long pieces side by side would have slits between them.
	 */
	public static Transformation over(Vec3 corner, Vec3 along, Vec3 up) {
		double angle = 0.5 * Math.atan2(2 * along.dot(up), along.lengthSqr() - up.lengthSqr()), cos = Math.cos(angle), sin = Math.sin(angle);
		Vec3 x = along.scale(cos).add(up.scale(sin)), y = up.scale(cos).subtract(along.scale(sin));
		float wide = (float) x.length(), high = (float) y.length();
		x = x.normalize();
		y = y.normalize();
		Vec3 z = x.cross(y);
		Matrix3f turned = new Matrix3f((float) x.x, (float) x.y, (float) x.z, (float) y.x, (float) y.y, (float) y.z, (float) z.x, (float) z.y, (float) z.z);
		return new Transformation(new Vector3f((float) corner.x, (float) corner.y, (float) corner.z), new Quaternionf().setFromNormalized(turned), new Vector3f(wide, high, 1),
			new Quaternionf().rotationZ((float) -angle));
	}
}

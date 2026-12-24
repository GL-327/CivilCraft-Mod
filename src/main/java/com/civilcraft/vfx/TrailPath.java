package com.civilcraft.vfx;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.Vec3;

/** The points a moving thing has passed through, newest last, kept at least {@code spacing} apart and never more than {@code max}. */
final class TrailPath {
	private final List<Vec3> points = new ArrayList<>();
	private final int max;
	private final double spacing;

	TrailPath(int max, double spacing) {
		this.max = Math.max(2, max);
		this.spacing = Math.max(0.01, spacing);
	}

	/** Records the point unless it is too close to the last one. The oldest point is dropped when the trail is full. */
	boolean offer(Vec3 p) {
		if (!points.isEmpty() && points.get(points.size() - 1).distanceTo(p) < spacing) {
			return false;
		}
		points.add(p);
		if (points.size() > max) {
			points.remove(0);
		}
		return true;
	}

	/** Moves the newest point to {@code p} without adding one, so the head follows the thing between samples. */
	void follow(Vec3 p) {
		if (points.isEmpty()) {
			points.add(p);
		} else {
			points.set(points.size() - 1, p);
		}
	}

	/** Drops the oldest point; a trail left alone shortens to nothing this way. */
	void decay() {
		if (!points.isEmpty()) {
			points.remove(0);
		}
	}

	int size() {
		return points.size();
	}

	int segments() {
		return Math.max(0, points.size() - 1);
	}

	Vec3 get(int i) {
		return points.get(i);
	}

	/** Width of segment {@code i} (0 is the oldest): {@code tail} at the old end growing to {@code head} at the new one. */
	double width(int i, double tail, double head) {
		int n = segments();
		return Ease.lerp(tail, head, n <= 1 ? 1 : (double) i / (n - 1));
	}

	/** Brightness 0..1 of segment {@code i}, rising towards the head, so the old end fades. */
	double glow(int i) {
		int n = segments();
		return n <= 1 ? 1 : 0.25 + 0.75 * i / (n - 1);
	}

	/** Pieces a ribbon of this length needs, so its element cost is known before it starts. */
	static int pieces(int max) {
		return Math.max(1, Math.max(2, max) - 1);
	}
}

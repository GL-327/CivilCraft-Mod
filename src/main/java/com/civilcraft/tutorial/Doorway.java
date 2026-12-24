package com.civilcraft.tutorial;

import com.civilcraft.core.Tasks;
import com.civilcraft.core.text.Txt;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.labs.Parts;
import eu.pb4.polymer.virtualentity.api.elements.BlockDisplayElement;
import eu.pb4.polymer.virtualentity.api.elements.TextDisplayElement;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.Display;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * The practice ring the tutorial has the player fit: eight loose segments in the places of the doorway hall's ring and four leaves
 * for its opening, standing on {@code floor} beside the real ring. It is sent to this player only. A ring segment used on it fits the
 * nearest loose piece and an aperture leaf fits once the ring is whole, as at a real ring. The real doorway is the builders' own work.
 * This is the rehearsal, so nobody who walks the tutorial can leave the hall's one doorway half done.
 *
 * <p>A Bedrock client draws no block displays, so for one the pieces are blocks that only its player is told of. The world itself has
 * air there. They are sent again every little while, since a click makes the server tell the client what is really there.
 */
final class Doorway {
	static final int SEGMENTS = PracticeParts.SEGMENTS;
	static final int LEAVES = PracticeParts.LEAVES;
	private static final int LIT = 0x8FD8FF;
	private static final int BROKEN = 0x555566;

	/** What using a part on the practice ring did. */
	enum Fit {
		FITTED,
		/** The leaves wait for a whole ring. */
		RING_FIRST,
		TOO_FAR,
		/** Nothing of that kind is left to fit. */
		NONE_LEFT
	}

	/**
	 * How big the ring is and which way it stands: {@code radius} blocks, its middle {@code centre} blocks over the floor, and the
	 * ring faces {@code yawDegrees} (0 faces south, so the ring stands across the x axis).
	 */
	record Shape(double radius, double centre, float yawDegrees) {
		/** The size it was first drawn at, for a Capitol that has no ring marks. */
		static final Shape SMALL = new Shape(1.7, 1.8, 0f);

		/**
		 * The ring from the doorway hall's marks. {@code mount} is the cell at the foot of the ring and {@code east} and {@code west}
		 * are the cells at either end of the ring across its middle. All are block cells.
		 */
		static Shape of(Anchor.Pos mount, Anchor.Pos east, Anchor.Pos west) {
			double across = Math.hypot(east.x() - west.x(), east.z() - west.z());
			if (across < 1) {
				return SMALL;
			}
			double yaw = Math.toDegrees(Math.atan2(-(east.z() - west.z()), east.x() - west.x()));
			double middle = (east.y() + west.y()) / 2 + 0.5 - mount.y();
			return new Shape(across / 2, middle, (float) yaw);
		}

		double scale() {
			return radius / SMALL.radius;
		}

		/** The unit step along the ring's width, towards its east end, level with the ground. */
		Vec3 across() {
			double yaw = Math.toRadians(yawDegrees);
			return new Vec3(Math.cos(yaw), 0, -Math.sin(yaw));
		}

		private Vec3 spot(double across, double up) {
			return across().scale(across).add(0, centre + up, 0);
		}

		/** Where a piece of the ring sits: round a circle that stands upright and faces the way the ring does. */
		Vec3 segment(int i) {
			double a = Math.PI * 2 * i / SEGMENTS;
			return spot(Math.cos(a) * radius, Math.sin(a) * radius);
		}

		/** The leaves lie in the opening: the top, the east side, the bottom and the west side. */
		Vec3 leaf(int i) {
			double d = radius * 2 / 3;
			return switch (i) {
				case 0 -> spot(0, d);
				case 1 -> spot(d, 0);
				case 2 -> spot(0, -d);
				default -> spot(-d, 0);
			};
		}

		/** Whether a ring on {@code floor} would stand in the open: no wall where a piece goes and ground under its foot. */
		boolean open(ServerLevel level, Vec3 floor) {
			for (int i = 0; i < SEGMENTS; i++) {
				if (!free(level.getBlockState(BlockPos.containing(floor.add(segment(i)))))) {
					return false;
				}
			}
			return !level.getBlockState(BlockPos.containing(floor).below()).isAir();
		}
	}

	/** How far from the ring's middle a part still reaches it, in blocks beyond its own size. */
	private static final double REACH = 8;

	private final ServerPlayer player;
	private final Shape shape;
	private final PrivateScene scene;
	private final List<BlockDisplayElement> segments = new ArrayList<>();
	private final List<BlockDisplayElement> leaves = new ArrayList<>();
	private final boolean[] segmentFitted = new boolean[SEGMENTS];
	private final boolean[] leafFitted = new boolean[LEAVES];
	private final TextDisplayElement label;
	private final Runnable onMend;
	private final boolean bedrock;
	private final ServerLevel level;
	private boolean mended;

	/** {@code used} runs when the player clicks the ring, hits it or taps it, whatever they hold. */
	Doorway(ServerPlayer player, Vec3 floor, Shape shape, boolean bedrock, Runnable used, Runnable onMend) {
		this.player = player;
		this.level = player.level();
		this.shape = shape;
		this.bedrock = bedrock;
		this.onMend = onMend;
		scene = new PrivateScene(player, floor);
		for (int i = 0; i < SEGMENTS; i++) {
			BlockDisplayElement piece = Displays.fullBright(Displays.block(Displays.concrete(BROKEN), segmentShape(i, false)));
			piece.setViewRange(1f);
			Vec3 at = shape.segment(i);
			segments.add(scene.add(piece, at.x, at.y, at.z));
		}
		for (int i = 0; i < LEAVES; i++) {
			BlockDisplayElement leaf = Displays.fullBright(Displays.block(Displays.concrete(BROKEN), leafShape(i, false)));
			leaf.setViewRange(1f);
			Vec3 at = shape.leaf(i);
			leaves.add(scene.add(leaf, at.x, at.y, at.z));
		}
		label = Displays.fullBright(Displays.text(Txt.of(labelText()), Xf.at(0, 0, 0).scale(2f)));
		Displays.billboard(label, Display.BillboardConstraints.CENTER);
		label.setBackground(0);
		label.setViewRange(1f);
		scene.add(label, 0, shape.centre() + shape.radius() + 0.9, 0);
		Clickable.attach(scene.holder(), (float) (3.2 * shape.scale()), (float) (3.6 * shape.scale()), (by, attack) -> {
			if (by.getUUID().equals(player.getUUID())) {
				used.run();
			}
		});
	}

	/** The part a click with empty hands fits: a segment while any is loose and then a leaf. */
	String nextPart() {
		return segmentsLeft() > 0 ? Parts.SEGMENT : Parts.LEAF;
	}

	private String labelText() {
		if (mended) {
			return "&bPractice ring mended";
		}
		return "&bPractice ring\n&7" + Words.fill("{Use} the ring", bedrock) + "\n&7Ring segments left &f" + segmentsLeft() + "\n&7Leaves left &f" + leavesLeft();
	}

	private Xf segmentShape(int i, boolean whole) {
		double a = Math.PI * 2 * i / SEGMENTS;
		float turn = (float) Math.toDegrees(a) + 90f;
		float k = (float) shape.scale();
		return Xf.at(0, 0, 0).scale((whole ? 1.0f : 0.6f) * k, (whole ? 0.55f : 0.35f) * k, 0.5f * k).rotZ(whole ? turn : turn + 25f).centered();
	}

	private Xf leafShape(int i, boolean whole) {
		float length = (float) shape.radius();
		float thin = (float) (shape.radius() * 0.12);
		float flat = i % 2 == 0 ? 0f : 90f;
		return whole ? Xf.at(0, 0, 0).scale(length, thin, thin).rotZ(flat).centered() : Xf.at(0, 0, 0).scale(length * 0.5f, thin, thin).rotZ(flat + 20f).centered();
	}

	boolean mended() {
		return mended;
	}

	int segmentsLeft() {
		int left = 0;
		for (boolean fitted : segmentFitted) {
			left += fitted ? 0 : 1;
		}
		return left;
	}

	int leavesLeft() {
		int left = 0;
		for (boolean fitted : leafFitted) {
			left += fitted ? 0 : 1;
		}
		return left;
	}

	/**
	 * Fits one part for somebody standing at {@code from}: the loose segment nearest them, or the leaf nearest them once the ring is
	 * whole. {@code partId} is a ring segment or an aperture leaf. Anything else fits nothing.
	 */
	Fit fit(String partId, Vec3 from) {
		boolean ring = Parts.SEGMENT.equals(partId);
		if (!ring && !Parts.LEAF.equals(partId)) {
			return Fit.NONE_LEFT;
		}
		if (mended || (ring ? segmentsLeft() : leavesLeft()) == 0) {
			Txt.actionBar(player, "&7The practice ring has all it needs of that.");
			return Fit.NONE_LEFT;
		}
		if (!ring && segmentsLeft() > 0) {
			Txt.actionBar(player, "&cThe ring has to be whole first.");
			return Fit.RING_FIRST;
		}
		Vec3 middle = scene.origin().add(0, shape.centre(), 0);
		if (from.distanceTo(middle) > shape.radius() + REACH) {
			Txt.actionBar(player, "&7Get closer to the practice ring.");
			return Fit.TOO_FAR;
		}
		int index = nearest(ring, from);
		if (ring) {
			fitSegment(index);
		} else {
			fitLeaf(index);
		}
		if (segmentsLeft() == 0 && leavesLeft() == 0) {
			finish();
		} else {
			label.setText(Txt.of(labelText()));
			scene.push();
		}
		return Fit.FITTED;
	}

	private int nearest(boolean ring, Vec3 from) {
		boolean[] fitted = ring ? segmentFitted : leafFitted;
		int best = -1;
		double bestDistance = Double.MAX_VALUE;
		for (int i = 0; i < fitted.length; i++) {
			if (fitted[i]) {
				continue;
			}
			double d = scene.origin().add(ring ? shape.segment(i) : shape.leaf(i)).distanceTo(from);
			if (d < bestDistance) {
				bestDistance = d;
				best = i;
			}
		}
		return best;
	}

	private void fitSegment(int i) {
		segmentFitted[i] = true;
		BlockDisplayElement piece = segments.get(i);
		piece.setBlockState(Displays.concrete(LIT));
		Displays.glow(piece, LIT);
		Displays.tween(piece, segmentShape(i, true), 6);
		Vec3 at = scene.origin().add(shape.segment(i));
		Sfx.playTo(player, SoundEvents.ANVIL_LAND, 0.4f, 0.8f + 0.05f * i);
		player.level().sendParticles(player, ParticleTypes.END_ROD, false, false, at.x, at.y, at.z, 4, 0.1, 0.1, 0.1, 0.02);
	}

	private void fitLeaf(int i) {
		leafFitted[i] = true;
		BlockDisplayElement leaf = leaves.get(i);
		leaf.setBlockState(Displays.glass(LIT));
		Displays.glow(leaf, LIT);
		Displays.tween(leaf, leafShape(i, true), 6);
		Vec3 at = scene.origin().add(shape.leaf(i));
		Sfx.playTo(player, SoundEvents.IRON_TRAPDOOR_CLOSE, 0.6f, 1.2f);
		player.level().sendParticles(player, ParticleTypes.END_ROD, false, false, at.x, at.y, at.z, 4, 0.1, 0.1, 0.1, 0.02);
	}

	private void finish() {
		mended = true;
		Sfx.playTo(player, SoundEvents.PORTAL_TRAVEL, 0.3f, 1.8f);
		label.setText(Txt.of(labelText()));
		scene.push();
		Tasks.later(8, () -> {
			if (scene.alive()) {
				scene.push();
			}
			onMend.run();
		});
	}

	void tick() {
		if (scene.alive()) {
			scene.attach();
			scene.push();
			if (bedrock) {
				blocks(true);
			}
		}
	}

	/** Tells a Bedrock player of the ring's blocks, or of what the world really has there. Only air is ever dressed. */
	private void blocks(boolean show) {
		for (int i = 0; i < SEGMENTS; i++) {
			tell(shape.segment(i), show ? (segmentFitted[i] ? Blocks.SEA_LANTERN : Blocks.CONCRETE.gray()).defaultBlockState() : null);
		}
		for (int i = 0; i < LEAVES; i++) {
			tell(shape.leaf(i), show ? (leafFitted[i] ? Blocks.STAINED_GLASS.lightBlue() : Blocks.STAINED_GLASS.gray()).defaultBlockState() : null);
		}
	}

	/** The city hangs lights nobody sees in its halls. */
	private static boolean free(BlockState state) {
		return state.isAir() || state.is(Blocks.LIGHT);
	}

	private void tell(Vec3 spot, @Nullable BlockState as) {
		BlockPos pos = BlockPos.containing(scene.origin().add(spot));
		if (!level.isLoaded(pos) || !free(level.getBlockState(pos))) {
			return;
		}
		player.connection.send(new ClientboundBlockUpdatePacket(pos, as == null ? level.getBlockState(pos) : as));
	}

	boolean alive() {
		return scene.alive();
	}

	void stop() {
		if (bedrock && scene.alive() && !player.hasDisconnected()) {
			blocks(false);
		}
		scene.destroy();
	}
}

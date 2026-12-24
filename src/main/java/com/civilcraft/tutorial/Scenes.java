package com.civilcraft.tutorial;

import com.civilcraft.vfx.Viewers;
import com.civilcraft.world.capitol.Capitol;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Everything the tutorial has standing for one player: the arrow and whatever their step needs beside it. All of it is sent to them
 * alone, and what a step no longer needs comes down the next time {@link #update} is called.
 */
final class Scenes {
	/** Nearer than this to a thing that stands out by itself, the arrow over it is only in the way. */
	private static final double PLAIN = 5;
	/** One click reaches the server as a use of the item and of the block, so what follows this close is the same click. */
	private static final int CLICK_TICKS = 4;
	/** Where the practice ring may stand, in blocks along the hall from the real one. The first in the open is taken. */
	private static final double[] PLACES = {-Tutorial.PRACTICE_GAP, Tutorial.PRACTICE_GAP, -8, 8, -10, 10, -7, 7, -12, 12};

	private final ServerPlayer player;
	private final Runnable bossDown;
	private final Runnable mended;
	private final Pointer pointer = new Pointer();
	private ServerLevel level;
	private boolean bedrock;
	private @Nullable Demo demo;
	private @Nullable TutorialBoss boss;
	private @Nullable Vec3 bossAt;
	private @Nullable Doorway door;
	private @Nullable Vec3 doorAt;
	private @Nullable Board board;
	private long clickedAt = -CLICK_TICKS;

	Scenes(ServerPlayer player, Runnable bossDown, Runnable mended) {
		this.player = player;
		this.level = player.level();
		this.bedrock = Viewers.bedrock(player);
		this.bossDown = bossDown;
		this.mended = mended;
	}

	void clear() {
		pointer.clear();
		stopDemo();
		stopBoss();
		stopDoor();
		stopBoard();
	}

	private void stopDemo() {
		if (demo != null) {
			demo.stop();
			demo = null;
		}
	}

	private void stopBoss() {
		if (boss != null) {
			boss.stop();
			boss = null;
		}
	}

	private void stopDoor() {
		if (door != null) {
			door.stop();
			door = null;
			doorAt = null;
		}
	}

	private void stopBoard() {
		if (board != null) {
			board.stop();
			board = null;
		}
	}

	/** Puts up what the step needs, takes down the rest and keeps it all moving. {@code fought} is whether the boss is down already. */
	void update(Step step, Anchor.@Nullable Pos target, boolean fought, int ticks) {
		if (level != player.level() || bedrock != Viewers.bedrock(player)) {
			clear();
			level = player.level();
			bedrock = Viewers.bedrock(player);
		}
		boolean overworld = level.dimension() == Level.OVERWORLD;
		demo(step, target, overworld);
		boss(step, fought, overworld);
		door(step, target, overworld);
		board(step, overworld);
		point(step, target, overworld);
		if (demo != null) {
			demo.tick(ticks);
		}
		if (boss != null) {
			boss.tick(ticks);
		}
		if (door != null) {
			door.tick();
		}
		if (board != null) {
			board.tick();
		}
	}

	private void demo(Step step, Anchor.@Nullable Pos target, boolean overworld) {
		boolean enchants = step.enter() == Step.Effect.ENCHANT_DEMO;
		boolean wanted = overworld && (enchants || step.enter() == Step.Effect.GEAR_DEMO);
		if (!wanted) {
			stopDemo();
		} else if (demo == null && target != null) {
			demo = new Demo(player, new Vec3(target.x(), target.y(), target.z()), enchants, bedrock);
		}
	}

	private void boss(Step step, boolean fought, boolean overworld) {
		if (step.enter() != Step.Effect.BOSS || fought || !overworld) {
			stopBoss();
			return;
		}
		if (boss != null) {
			return;
		}
		if (bossAt == null) {
			Capitol.Marker fight = Capitol.marker(Steps.FIGHT);
			bossAt = fight != null ? Vec3.atBottomCenterOf(fight.pos()) : inFront();
		}
		boss = new TutorialBoss(player, bossAt, bedrock, bossDown);
	}

	private Vec3 inFront() {
		Vec3 look = player.getLookAngle();
		Vec3 flat = new Vec3(look.x, 0, look.z);
		return player.position().add((flat.lengthSqr() < 1.0E-4 ? new Vec3(0, 0, 1) : flat.normalize()).scale(4));
	}

	private void door(Step step, Anchor.@Nullable Pos target, boolean overworld) {
		int at = Steps.indexOf(step.id());
		if (!overworld || at < Steps.indexOf("door_desk") || at > Steps.indexOf(Steps.THROUGH)) {
			stopDoor();
			return;
		}
		if (door != null || target == null) {
			return;
		}
		Capitol.Marker ring = Capitol.marker(Steps.DOORWAY);
		Doorway.Shape shape = ringShape(ring);
		doorAt = ring != null ? beside(Vec3.atBottomCenterOf(ring.pos()), shape) : new Vec3(target.x(), target.y(), target.z());
		door = new Doorway(player, doorAt, shape, bedrock, () -> Tutorial.fitPractice(player, PracticeItem.part(player.getMainHandItem())), mended);
	}

	/** Beside the real ring along its width, so the two can be seen together, and in the open wherever the hall has its walls now. */
	private Vec3 beside(Vec3 ring, Doorway.Shape shape) {
		for (double along : PLACES) {
			Vec3 floor = ring.add(shape.across().scale(along));
			if (shape.open(level, floor)) {
				return floor;
			}
		}
		return ring.add(shape.across().scale(PLACES[0]));
	}

	/** The size and way of the doorway hall's ring, from its marks. The small ring when the hall is not there. */
	private static Doorway.Shape ringShape(Capitol.@Nullable Marker mount) {
		Capitol.Marker east = Capitol.marker(Steps.RING_EAST);
		Capitol.Marker west = Capitol.marker(Steps.RING_WEST);
		if (mount == null || east == null || west == null) {
			return Doorway.Shape.SMALL;
		}
		return Doorway.Shape.of(cell(mount.pos()), cell(east.pos()), cell(west.pos()));
	}

	private static Anchor.Pos cell(BlockPos pos) {
		return new Anchor.Pos(pos.getX(), pos.getY(), pos.getZ());
	}

	private void board(Step step, boolean overworld) {
		Capitol.Marker mark = overworld && (step.id().equals("bounty_walk") || step.id().equals("bounty_use")) ? Capitol.marker(Steps.BOARD) : null;
		if (mark == null) {
			stopBoard();
		} else if (board == null) {
			Capitol.Marker yard = Capitol.marker(Steps.FIGHT);
			Vec3 towards = (yard != null ? Vec3.atBottomCenterOf(yard.pos()) : player.position()).subtract(Vec3.atBottomCenterOf(mark.pos()));
			board = new Board(player, Vec3.atBottomCenterOf(mark.pos()), towards, bedrock, () -> Tutorial.bounty(player));
		}
	}

	/** Where the player has to go: the step's own place or the practice ring, which stands beside the place the step names. */
	Anchor.@Nullable Pos place(Step step, Anchor.@Nullable Pos target) {
		return step.id().equals("door_mend") && doorAt != null ? Tutorial.pos(doorAt) : target;
	}

	private void point(Step step, Anchor.@Nullable Pos target, boolean overworld) {
		Anchor.Pos to = place(step, target);
		boolean plain = boss != null || board != null || step.id().equals("door_mend") && door != null;
		if (to == null || WhereTo.leads(player) || overworld != (step.place() == Step.Place.CAPITOL)
			|| plain && Math.hypot(to.x() - player.getX(), to.z() - player.getZ()) < PLAIN) {
			pointer.clear();
			return;
		}
		pointer.update(player, overworld ? lead(player, to) : ground(to), bedrock);
	}

	/** Where the arrow stands: the next corner of the Capitol's streets on the way to the target, or the target when no street leads there. */
	static Anchor.Pos lead(ServerPlayer player, Anchor.Pos target) {
		Vec3 to = new Vec3(target.x(), Double.isNaN(target.y()) ? player.getY() : target.y(), target.z());
		Vec3 next = Capitol.streets().next(player.position(), to);
		return next.equals(to) ? target : Tutorial.pos(next);
	}

	/** A place with no height of its own, on the ground as it lies. */
	private Anchor.Pos ground(Anchor.Pos target) {
		if (!Double.isNaN(target.y())) {
			return target;
		}
		BlockPos column = BlockPos.containing(target.x(), player.getY(), target.z());
		double y = level.isLoaded(column) ? level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, column.getX(), column.getZ()) : player.getY();
		return new Anchor.Pos(target.x(), y, target.z());
	}

	/** Whether the practice ring is whole. */
	boolean ringWhole() {
		return door != null && door.mended();
	}

	/**
	 * Fits a part in the practice ring: {@code part}, or whatever the ring wants next when it is null. The practice part it stands for
	 * leaves the pack. Clicks that come together count once.
	 */
	void fit(@Nullable String part, long now) {
		if (door == null || door.mended() || now - clickedAt < CLICK_TICKS) {
			return;
		}
		clickedAt = now;
		String id = part != null ? part : door.nextPart();
		if (door.fit(id, player.position()) == Doorway.Fit.FITTED) {
			PracticeItem.takeOne(player, id);
		}
	}
}

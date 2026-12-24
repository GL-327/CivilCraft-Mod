package com.civilcraft.items.ability.campus;

import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.Seat;
import com.civilcraft.items.ability.finds.Finds;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Something somebody sits on that goes along the ground: up and down with it, over an edge through the air and to a stop at a wall. What
 * makes it go is up to each kind.
 */
abstract class Ride extends Act {
	/** How much higher the ground may be on the next step for it to get up there. */
	private static final double CLIMBS = 1.05;
	/** Half as wide as a player. */
	private static final double HALF = 0.3;
	private static final double FALLS = 0.08;
	private static final double FASTEST_FALL = 2.2;
	/** How far down the ground is looked for. */
	private static final int LOOKS = 4;

	final Entity carrier;
	final Scene scene;
	private final List<ItemDisplayElement> parts = new ArrayList<>();
	/** How high over the ground the middle of the thing is, and the feet of whoever sits on it. */
	private final double high;
	private final double feet;
	final Seat seat;
	Vec3 at;
	/** Which way it goes, in degrees, and how far in a tick. Below nothing it goes backwards. */
	float heading;
	double speed;
	private double fall;
	private boolean air;
	private float pitch;
	/** What it went down on this step, or up when below nothing. */
	double drop;

	Ride(ServerPlayer owner, Entity carrier, Seat seat, Vec3 at, double high, double feet) {
		super(owner);
		this.carrier = carrier;
		this.seat = seat;
		this.at = at;
		this.high = high;
		this.feet = feet;
		heading = owner.getYRot();
		scene = Scene.on(carrier).budget(SceneVfx.Kind.ESSENTIAL, 3).javaOnly();
	}

	final ItemDisplayElement part(String piece, Xf xf) {
		ItemDisplayElement element = Displays.viewRange(Finds.piece(piece, xf), 1.6f);
		element.setTeleportDuration(Seat.GLIDE);
		parts.add(element);
		return scene.add(element);
	}

	/** Sets heading and speed for the next step. Returns false to end the ride. */
	abstract boolean drive(int age, BlockState under);

	/** Something was in the way and it stands still now. {@code hard} is how fast it was going. */
	void bump(double hard) {
	}

	/** It came down again after a fall of so many blocks. */
	void land(double height) {
	}

	private double fellFrom = Double.NaN;

	@Override
	protected final boolean step(int age) {
		if (!seat.taken() || !drive(age, under())) {
			return false;
		}
		Vec3 way = Vec3.directionFromRotation(0, heading).scale(speed);
		Vec3 to = at.add(way);
		double ground = ground(to);
		drop = 0;
		if (air || Double.isNaN(ground) || ground < at.y - CLIMBS) {
			// Over an edge, or nothing under it for as far as was looked.
			if (!air) {
				air = true;
				fellFrom = at.y;
				fall = 0;
			}
			fall = Math.min(FASTEST_FALL, fall + FALLS);
			double y = at.y - fall;
			if (!Double.isNaN(ground) && y <= ground) {
				air = false;
				land(fellFrom - ground);
				y = ground;
			}
			to = new Vec3(to.x, y, to.z);
			if (y < level.getMinY() - 8) {
				return false;
			}
		} else {
			// Up a step at once, or the rider would be in it. Down one over two ticks, which with the glide of the display makes a stair a slope.
			double rise = Math.max(-0.5, ground - at.y);
			drop = -rise;
			to = new Vec3(to.x, at.y + rise, to.z);
		}
		if (!seat.move(to.add(0, feet, 0))) {
			if (air && seat.move(new Vec3(at.x, to.y + feet, at.z))) {
				to = new Vec3(at.x, to.y, at.z);
			} else {
				double hard = Math.abs(speed);
				speed = 0;
				bump(hard);
				if (air) {
					return false;
				}
				seat.move(at.add(0, feet, 0));
				place(0);
				return true;
			}
		}
		double run = Math.max(0.05, Math.hypot(to.x - at.x, to.z - at.z));
		float tilt = (float) Math.toDegrees(Math.atan2(at.y - to.y, run)) * (speed < 0 ? -1 : 1);
		at = to;
		place(air ? Math.clamp(tilt, -40, 40) : run < 0.06 ? 0 : tilt);
		return true;
	}

	final boolean flies() {
		return air;
	}

	private void place(float tilt) {
		pitch += (Math.clamp(tilt, -45, 45) - pitch) * 0.35f;
		carrier.setPos(at.x, at.y + high, at.z);
		for (ItemDisplayElement element : parts) {
			element.setYaw(heading);
			element.setPitch(pitch);
		}
		scene.touch();
	}

	/** The block it goes over. */
	final BlockState under() {
		BlockPos pos = BlockPos.containing(at.x, at.y + 0.2, at.z);
		BlockState thin = level.getBlockState(pos);
		return thin.getCollisionShape(level, pos).isEmpty() && thin.getFluidState().isEmpty() ? level.getBlockState(BlockPos.containing(at.x, at.y - 0.1, at.z)) : thin;
	}

	/** The highest ground under any corner of whoever rides, so that they are never set down into the edge they come over. */
	private double ground(Vec3 to) {
		double high = Double.NaN;
		for (int i = 0; i < 5; i++) {
			double x = i == 4 ? 0 : (i & 1) == 0 ? -HALF : HALF, z = i == 4 ? 0 : i < 2 ? -HALF : HALF;
			double here = ground(level, to.add(x, 0, z), at.y);
			high = Double.isNaN(high) || here > high ? here : high;
		}
		return high;
	}

	/** The height of what it can stand on under a place, or over it by as much as it climbs. Water counts, since it has to stop there. */
	static double ground(ServerLevel level, Vec3 to, double y) {
		BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
		int top = Mth.floor(y + CLIMBS), low = Mth.floor(y) - LOOKS;
		for (int h = top; h >= low; h--) {
			pos.set(Mth.floor(to.x), h, Mth.floor(to.z));
			if (!level.isLoaded(pos)) {
				return Double.NaN;
			}
			BlockState state = level.getBlockState(pos);
			if (!state.getFluidState().isEmpty() && state.getFluidState().is(FluidTags.WATER)) {
				return h + state.getFluidState().getHeight(level, pos) - 0.4;
			}
			var shape = state.getCollisionShape(level, pos);
			if (!shape.isEmpty()) {
				double high = h + shape.max(Direction.Axis.Y);
				if (high <= y + CLIMBS) {
					return high;
				}
			}
		}
		return Double.NaN;
	}

	/** Sits somebody down on the ground they stand on. Null when there is no room or they cannot sit. */
	static @Nullable Vec3 start(ServerPlayer player) {
		double ground = ground(player.level(), player.position(), player.getY());
		return Double.isNaN(ground) || player.getY() - ground > 1.2 ? null : new Vec3(player.getX(), ground, player.getZ());
	}

	@Override
	protected void end(boolean cut) {
		seat.leave();
		scene.stop();
		Seat.drop(carrier);
	}
}

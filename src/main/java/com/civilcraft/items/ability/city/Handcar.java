package com.civilcraft.items.ability.city;

import com.civilcraft.core.Tasks;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Terrain;
import com.civilcraft.vfx.Vfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Handcar Whistle: a small rail car rolls up from behind, takes its owner on and goes where they look, on a beam it lays itself. */
final class Handcar extends Act {
	private static final int TIME = 160;
	/** Ticks the car takes to roll up, and how far back it starts, in lengths of the beam. */
	private static final int ROLLS_UP = 6;
	private static final int BACK = 4;
	private static final int STAYS = 14;
	private static final int GREEN = 0x3E8E50;
	private static final int WHITE = 0xF4F4EC;
	/** Heights over the ground the beam lies on: the beam sunk in a little, the car on it and the feet of somebody who sits in it. */
	private static final double BEAM = 0.25;
	private static final double CAR = 0.655;
	private static final double FEET = 0.165;
	private static final double HALF = 0.45;
	private static final double TALL = 1.8;

	private final RailPath path;
	private final Entity carrier;
	private final Scene car;
	private final ItemDisplayElement body;
	private final ItemDisplayElement lever;
	private @Nullable Seat seat;
	private double s = -BACK;
	private boolean walled;
	private boolean arrived;

	private Handcar(ServerPlayer owner, Vec3 floor, Entity carrier) {
		super(owner);
		this.carrier = carrier;
		path = new RailPath(floor.x, floor.y, floor.z, owner.getYRot());
		car = Scene.on(carrier).budget(SceneVfx.Kind.ESSENTIAL, 2).javaOnly();
		body = hang("handcar", Xf.identity().scale(0.3f));
		lever = hang("handcar_lever", lever(0).scale(0.3f));
		place();
		car.start();
	}

	static boolean blow(AbilityUse use) {
		ServerPlayer player = use.player();
		Vec3 at = player.position();
		Sfx.play(use.level(), at.add(0, 1.6, 0), SoundEvents.NOTE_BLOCK_FLUTE.value(), 1.4f, 1.5f);
		Tasks.later(3, () -> Sfx.play(use.level(), at.add(0, 1.6, 0), SoundEvents.NOTE_BLOCK_FLUTE.value(), 1.6f, 1.9f));
		if (Act.of(player, Handcar.class) != null || player.isPassenger()) {
			return false;
		}
		double ground = Terrain.surface(use.level(), at.x, at.z, at.y + 0.01, 0, 1, new BlockPos.MutableBlockPos());
		Vec3 floor = new Vec3(at.x, Double.isNaN(ground) ? at.y : Math.min(at.y, ground), at.z);
		if (!fits(player, floor.x, floor.y, floor.z)) {
			return City.refuse(player, "There is no room for the car here.");
		}
		Entity carrier = Seat.carrier(use.level(), at, false);
		if (carrier == null) {
			return false;
		}
		new Handcar(player, floor, carrier).begin();
		return true;
	}

	private ItemDisplayElement hang(String part, Xf xf) {
		ItemDisplayElement element = Displays.viewRange(Parts.shaded(part, xf), 1.4f);
		element.setTeleportDuration(Seat.GLIDE);
		return car.add(element);
	}

	/** The lever on its post in front of the bench, rocked by so many degrees. */
	private static Xf lever(double rock) {
		return Xf.at(0, 0.1, 0.3375).rotX((float) rock);
	}

	/** Whether the car and somebody sitting in it fit over a piece of ground. Lava is not ground. */
	private static boolean fits(ServerPlayer rider, double x, double y, double z) {
		BlockPos feet = BlockPos.containing(x, y + 0.5, z);
		return rider.level().hasChunkAt(feet) && !rider.level().getFluidState(feet).is(FluidTags.LAVA) && !rider.level().getFluidState(feet.below()).is(FluidTags.LAVA)
			&& rider.level().getWorldBorder().isWithinBounds(feet)
			&& rider.level().noCollision(rider, new AABB(x - HALF, y + FEET, z - HALF, x + HALF, y + FEET + TALL, z + HALF));
	}

	@Override
	protected boolean step(int age) {
		if (age < BACK) {
			// The first lengths come up behind the player, where there is room for them.
			RailPath.Node a = path.at(age - BACK), b = path.at(age - BACK + 1);
			if (fits(owner, a.x(), a.y(), a.z())) {
				beam(a, b, ROLLS_UP + STAYS);
			}
		}
		if (!walled && age < TIME - RailPath.AHEAD && path.end() < Math.max(0, s) + RailPath.AHEAD) {
			walled = !path.lay(owner.getYRot(), owner.getXRot(), (x, y, z) -> fits(owner, x, y, z));
			if (!walled) {
				beam(path.node(path.end() - 1), path.node(path.end()), RailPath.AHEAD + STAYS);
			}
		}
		if (age == 1) {
			car.tween(body, Xf.identity(), 4);
			car.tween(lever, lever(0), 4);
		}
		if (seat == null) {
			s = Math.min(0, s + BACK / (double) ROLLS_UP);
			place();
			return s < 0 || sit();
		}
		if (!seat.taken()) {
			return false;
		}
		double left = path.end() - s;
		if (left < 0.01) {
			arrived = true;
			return false;
		}
		s += RailPath.speed(walled || age >= TIME - RailPath.AHEAD ? left : Math.max(left, 3));
		RailPath.Node now = path.at(s);
		if (!seat.move(new Vec3(now.x(), now.y() + FEET, now.z()))) {
			return false;
		}
		place();
		ride(age);
		return true;
	}

	private boolean sit() {
		RailPath.Node now = path.at(0);
		Vec3 at = new Vec3(now.x(), now.y() + FEET, now.z());
		if (owner.position().distanceToSqr(at) > 9 || owner.isPassenger()) {
			City.tell(owner, "&7The car left without you.");
			return false;
		}
		seat = Seat.take(owner, at, true);
		if (seat == null) {
			return City.refuse(owner, "There is no room for the car here.");
		}
		Sfx.play(level, at, SoundEvents.HORSE_SADDLE.value(), 0.8f, 1.2f);
		Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BELL.value(), 1f, 1.5f);
		City.tell(owner, "&fIt goes where you look. &7Sneak to get off.");
		return true;
	}

	/** Puts the car on the beam, turned the way the beam goes under it. */
	private void place() {
		RailPath.Node back = path.at(s), front = path.at(s + 1);
		double run = Math.hypot(front.x() - back.x(), front.z() - back.z());
		float yaw = run < 1e-6 ? (float) back.yaw() : (float) Math.toDegrees(Math.atan2(back.x() - front.x(), front.z() - back.z()));
		float pitch = (float) -Math.toDegrees(Math.atan2(front.y() - back.y(), Math.max(1e-6, run)));
		carrier.setPos((back.x() + front.x()) / 2, (back.y() + front.y()) / 2 + CAR, (back.z() + front.z()) / 2);
		for (ItemDisplayElement element : new ItemDisplayElement[] {body, lever}) {
			element.setYaw(yaw);
			element.setPitch(pitch);
		}
		car.touch();
	}

	/** One length of the beam. It comes up out of nothing, waits for the car and sinks away behind it. */
	private void beam(RailPath.Node a, RailPath.Node b, int stays) {
		Vec3 from = new Vec3(a.x(), a.y() + BEAM, a.z()), to = new Vec3(b.x(), b.y() + BEAM, b.z());
		Vec3 way = to.subtract(from);
		float yaw = (float) Math.toDegrees(Math.atan2(way.x, way.z)), tilt = (float) -Math.toDegrees(Math.atan2(way.y, Math.hypot(way.x, way.z)));
		float length = (float) way.length() * 1.02f;
		Scene piece = Scene.at(level, from.lerp(to, 0.5)).budget(SceneVfx.Kind.COSMETIC, 1).javaOnly();
		ItemDisplayElement beam = piece.add(Displays.viewRange(Parts.shaded("rail_beam", Xf.at(0, -0.5, 0).rotY(yaw).rotX(tilt).scale(0.4f, 0.4f, length * 0.2f)), 1.2f));
		piece.at(1, () -> piece.tween(beam, Xf.at(0, 0, 0).rotY(yaw).rotX(tilt).scale(1, 1, length), 3));
		piece.at(stays, () -> piece.tween(beam, Xf.at(0, -0.4, 0).rotY(yaw).rotX(tilt).scale(0.02f, 0.02f, length * 0.4f), 6));
		piece.lifetime(stays + 7).start();
		level.sendParticles(ParticleTypes.ELECTRIC_SPARK, to.x, to.y + 0.1, to.z, 3, 0.15, 0.05, 0.15, 0.2);
		Viewers.line(level, from, to, Viewers.dust(WHITE, 1.6f), 0.25);
		Viewers.line(level, from.add(0, 0.12, 0), to.add(0, 0.12, 0), Viewers.dust(GREEN, 0.9f), 0.3);
	}

	private void ride(int age) {
		Vec3 at = carrier.position();
		if (age % 4 == 0) {
			car.tween(lever, lever(age % 8 == 0 ? 15 : -15), 4);
			Sfx.play(level, at, City.sound("block.copper.step"), 0.5f, 1.3f);
		}
		if (age % 8 == 0) {
			Sfx.play(level, at, SoundEvents.IRON_TRAPDOOR_OPEN, 0.18f, 1.7f);
		}
		if (age % 18 == 0) {
			Sfx.play(level, at, SoundEvents.MINECART_RIDING, 0.5f, 1.2f);
		}
		if (walled && path.end() - s < 3) {
			level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y - 0.4, at.z, 8, 0.3, 0.05, 0.3, 0.4);
		}
		int left = (TIME - age) / 20;
		if (age % 20 == 0 && left <= 3 && left > 0) {
			City.tell(owner, "&fThe line ends in &e" + left + "s");
		}
	}

	@Override
	protected void end(boolean cut) {
		Vec3 at = carrier.position();
		if (seat != null) {
			seat.leave();
			seat = null;
		}
		if (!cut) {
			Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BELL.value(), 1f, arrived ? 1.2f : 1.5f);
			Sfx.play(level, at, SoundEvents.PISTON_CONTRACT, 0.5f, 1.4f);
			Vfx.puff(level, at, 1.2, WHITE);
			Fx.ring(level, at.add(0, -0.3, 0), 1.6, GREEN, 10);
		}
		car.stop();
		Seat.drop(carrier);
	}
}

package com.civilcraft.items.ability.campus;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.city.Seat;
import com.civilcraft.vfx.Clickable;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Vfx;
import com.civilcraft.vfx.Xf;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/**
 * Cart Key: calls a site cart and drives it. Forward goes where the driver looks, back brakes and then reverses and jump sounds the horn. It
 * is faster on a made road. Somebody else can click it to sit behind.
 */
final class Cart extends Ride {
	private static final double GOES = 0.46;
	private static final double ON_ROAD = 0.62;
	private static final double BACK = 0.18;
	private static final double PULLS = 0.022;
	private static final double BRAKES = 0.05;
	private static final float TURNS = 7;
	private static final float WHEEL = 0.34f;
	/** Its piece is drawn smaller than it is, since the roof would not fit in one otherwise. */
	private static final float SIZE = 1.25f;
	/** Ticks a full battery lasts and from when it says so. */
	private static final int BATTERY = 20 * 60 * 5;
	private static final int LOW = 20 * 20;
	private static final double SITS = 0.3;
	private static final double BEHIND = 0.85;
	private static final int HORN = 24;

	private final ItemDisplayElement[] wheels = new ItemDisplayElement[4];
	private @Nullable Seat rear;
	private double rolled;
	private int horn;
	private int used;
	private boolean told;

	private Cart(ServerPlayer owner, Entity carrier, Seat seat, Vec3 at) {
		super(owner, carrier, seat, at, 0.62, SITS);
		part("cart", Xf.identity().scale(SIZE));
		for (int i = 0; i < 4; i++) {
			wheels[i] = part("cart_wheel", wheel(i));
		}
		Clickable.attach(scene, new Vec3(0, -0.5, 0), 1.7f, 1.6f, (player, attack) -> {
			if (!attack) {
				climbIn(player);
			}
		});
		scene.start();
	}

	static boolean call(AbilityUse use) {
		ServerPlayer player = use.player();
		Cart running = Act.of(player, Cart.class);
		if (running != null || Act.of(player, Ride.class) != null || player.isPassenger()) {
			return false;
		}
		Vec3 at = start(player);
		if (at == null) {
			return City.refuse(player, "Stand on the ground first.");
		}
		if (use.level().getFluidState(player.blockPosition()).is(FluidTags.WATER)) {
			return City.refuse(player, "The cart stays out of the water.");
		}
		Seat seat = Seat.take(player, at.add(0, SITS, 0), true);
		Entity carrier = seat == null ? null : Seat.carrier(use.level(), at, false);
		if (carrier == null) {
			if (seat != null) {
				seat.leave();
			}
			return City.refuse(player, "There is no room for the cart here.");
		}
		new Cart(player, carrier, seat, at).begin();
		Vfx.puff(use.level(), at.add(0, 0.4, 0), 1.3, 0xE9E4D4);
		Sfx.play(use.level(), at, SoundEvents.PISTON_EXTEND, 0.6f, 1.6f);
		Sfx.play(use.level(), at, SoundEvents.NOTE_BLOCK_BIT.value(), 0.8f, 1.2f);
		City.tell(player, "&fForward drives where you look, back brakes, jump honks. &7Sneak to get off.");
		return true;
	}

	/** Where a wheel is, turned by as far as the cart has rolled. */
	private Xf wheel(int i) {
		double side = i % 2 == 0 ? -0.52 : 0.52, along = i < 2 ? 0.6 : -0.78;
		return Xf.at(side, -0.62 + WHEEL, along).rotX((float) Math.toDegrees(rolled / WHEEL));
	}

	private void climbIn(ServerPlayer player) {
		if (player == owner || rear != null && rear.taken() || player.isPassenger() || player.isShiftKeyDown() || Math.abs(speed) > 0.12) {
			return;
		}
		rear = Seat.take(player, behind(), false);
		if (rear != null) {
			Sfx.play(level, at, SoundEvents.HORSE_SADDLE.value(), 0.7f, 1.3f);
			City.tell(player, "&fYou sit behind &e" + owner.getPlainTextName() + "&f. &7Sneak to get off.");
		}
	}

	private Vec3 behind() {
		return at.add(Vec3.directionFromRotation(0, heading).scale(-BEHIND)).add(0, SITS, 0);
	}

	@Override
	boolean drive(int age, BlockState under) {
		if (rear != null) {
			if (!rear.taken()) {
				rear.leave();
				rear = null;
			} else if (!rear.move(behind())) {
				// No room behind on this step. They are taken along on the next one.
				rear.rider.resetFallDistance();
			}
		}
		if (under.getFluidState().is(FluidTags.WATER)) {
			City.tell(owner, "&7The cart will not go into the water.");
			return false;
		}
		Input keys = owner.getLastClientInput();
		boolean empty = used >= BATTERY;
		double most = road(under) ? ON_ROAD : GOES;
		if (keys.forward() && !empty) {
			used++;
			heading = Mth.approachDegrees(heading, owner.getYRot(), speed < 0.04 ? TURNS / 2 : TURNS);
			speed = speed > most ? Math.max(most, speed - PULLS) : Math.min(most, speed + PULLS);
		} else if (keys.backward() && !empty) {
			used++;
			speed = speed > 0 ? Math.max(0, speed - BRAKES) : Math.max(-BACK, speed - PULLS);
		} else {
			speed = Math.abs(speed) < 0.015 ? 0 : speed * (flies() ? 0.995 : 0.93);
		}
		if (keys.left() != keys.right() && Math.abs(speed) > 0.02) {
			heading += (keys.left() ? -4 : 4) * Math.signum((float) speed);
		}
		if (keys.jump() && horn <= 0) {
			honk();
		}
		horn--;
		roll(age);
		battery(age, empty);
		return !empty || Math.abs(speed) > 0;
	}

	/** Whether it is a made road, where a cart goes faster. */
	static boolean road(BlockState under) {
		return under.is(BlockTags.CONCRETE) || under.is(BlockTags.TERRACOTTA) || under.is(BlockTags.STONE_BRICKS) || under.is(BlockTags.SLABS) || under.is(Blocks.DIRT_PATH)
			|| under.is(Blocks.GRAVEL) || under.is(Blocks.SMOOTH_STONE) || under.is(Blocks.POLISHED_ANDESITE) || under.is(Blocks.POLISHED_TUFF) || under.is(Blocks.TUFF_BRICKS);
	}

	private void roll(int age) {
		rolled += speed;
		if (age % Seat.GLIDE == 0 && speed != 0) {
			for (int i = 0; i < wheels.length; i++) {
				scene.tween(wheels[i], wheel(i), Seat.GLIDE);
			}
		}
		if (age % 6 == 0 && Math.abs(speed) > 0.05) {
			Sfx.play(level, at, SoundEvents.MINECART_RIDING, (float) Math.abs(speed) * 0.35f, 1.5f + (float) Math.abs(speed));
		}
	}

	private void battery(int age, boolean empty) {
		int left = BATTERY - used;
		if (empty && !told) {
			told = true;
			City.tell(owner, "&7The battery is flat. It will be charged when you call it again.");
			Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BIT.value(), 0.8f, 0.6f);
		} else if (!empty && left <= LOW && left % 20 == 0 && age % 2 == 0) {
			City.tell(owner, "&eBattery low. &f" + left / 20 + "s");
		}
	}

	/** Creatures that have nothing against anybody get out of the way. */
	private void honk() {
		horn = HORN;
		Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BIT.value(), 1.6f, 0.75f);
		Sfx.play(level, at, SoundEvents.NOTE_BLOCK_BIT.value(), 1.6f, 0.95f);
		for (Mob mob : level.getEntitiesOfClass(Mob.class, new AABB(at, at).inflate(9, 3, 9), mob -> mob.getTarget() == null && !mob.isNoAi() && !mob.isPassenger())) {
			Vec3 away = mob.position().subtract(at).multiply(1, 0, 1);
			Vec3 to = mob.position().add((away.lengthSqr() < 0.01 ? new Vec3(1, 0, 0) : away.normalize()).scale(6));
			mob.getNavigation().moveTo(to.x, to.y, to.z, 1.4);
		}
	}

	@Override
	void bump(double hard) {
		if (hard > 0.2) {
			Sfx.play(level, at, City.sound("block.copper.break"), (float) Math.min(1, hard * 2), 0.8f);
			level.sendParticles(ParticleTypes.CRIT, at.x, at.y + 0.5, at.z, 8, 0.5, 0.2, 0.5, 0.2);
		}
	}

	@Override
	void land(double height) {
		if (height > 0.8) {
			Sfx.play(level, at, City.sound("block.copper.step"), 0.9f, 0.7f);
		}
	}

	@Override
	protected void end(boolean cut) {
		if (rear != null) {
			rear.leave();
			rear = null;
		}
		super.end(cut);
		if (!cut) {
			Vfx.puff(level, at.add(0, 0.4, 0), 1.3, 0xE9E4D4);
			Sfx.play(level, at, SoundEvents.PISTON_CONTRACT, 0.6f, 1.4f);
		}
	}

	@Override
	protected void left(ServerPlayer player) {
		if (rear != null && rear.rider == player) {
			rear.leave();
			rear = null;
		}
	}
}

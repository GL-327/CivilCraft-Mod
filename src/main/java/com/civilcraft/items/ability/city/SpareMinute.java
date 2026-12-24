package com.civilcraft.items.ability.city;

import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ability.Act;
import com.civilcraft.vfx.Displays;
import com.civilcraft.vfx.Fx;
import com.civilcraft.vfx.Scene;
import com.civilcraft.vfx.SceneVfx;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.vfx.Viewers;
import com.civilcraft.vfx.Xf;
import com.civilcraft.world.protect.Protection;
import eu.pb4.polymer.virtualentity.api.elements.ItemDisplayElement;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.AbstractFurnaceBlock;
import net.minecraft.world.level.block.BrewingStandBlock;
import net.minecraft.world.level.block.CampfireBlock;
import net.minecraft.world.level.block.CocoaBlock;
import net.minecraft.world.level.block.NetherWartBlock;
import net.minecraft.world.level.block.StemBlock;
import net.minecraft.world.level.block.SweetBerryBushBlock;
import net.minecraft.world.level.block.entity.AbstractFurnaceBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.entity.BrewingStandBlockEntity;
import net.minecraft.world.level.block.entity.CampfireBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jspecify.annotations.Nullable;

/** Spare Minute: a cog that turns on a furnace, a fire, a stand or a crop until a minute has passed there. */
final class SpareMinute extends Act {
	private static final int BRASS = 0xF0B84A;
	/** Chances a plant gets to grow and the steps it takes at most, about what two minutes in good soil do. */
	private static final int CHANCES = 20;
	private static final int STEPS = 2;
	private static final int TWEEN = 2;

	private final BlockPos pos;
	private final Direction face;
	private final double out;
	private final float size;
	private final Vec3 middle;
	private final Scene scene;
	private final ItemDisplayElement cog;
	private final ItemDisplayElement dial;
	private int grown;

	private SpareMinute(ServerPlayer owner, BlockPos pos, BlockState state, Direction face) {
		super(owner);
		this.pos = pos;
		boolean flat = isMachine(state) && !(state.getBlock() instanceof BrewingStandBlock) && !(state.getBlock() instanceof CampfireBlock);
		this.face = flat ? face : Direction.UP;
		this.size = flat ? 0.62f : 0.5f;
		// On a block it sits on the side that was clicked. Over a fire, a stand or a plant it floats.
		out = flat ? 0.6 : Math.max(0.2, state.getShape(level, pos).max(Direction.Axis.Y) - 0.5) + (state.getBlock() instanceof CampfireBlock ? 0.85 : 0.35);
		middle = Vec3.atCenterOf(pos);
		scene = Scene.at(level, middle).budget(SceneVfx.Kind.ESSENTIAL, 2).javaOnly();
		cog = scene.add(Displays.viewRange(Parts.thing(City.COG, on(0, 0.9).scale(0.05f)), 0.8f));
		dial = scene.add(Displays.viewRange(Displays.fullBright(Displays.item(Fx.stack("circle_ticks", BRASS), on(0, -0.06).scale(0.02f))), 0.6f));
		scene.start();
	}

	/** Whether this block would open a menu before the cog could be set on it. */
	static boolean opens(ServerLevel level, BlockPos pos) {
		BlockState state = level.getBlockState(pos);
		return state.getBlock() instanceof AbstractFurnaceBlock || state.getBlock() instanceof BrewingStandBlock;
	}

	static boolean wind(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		BlockPos pos = use.context().block();
		if (pos == null) {
			return false;
		}
		BlockState state = level.getBlockState(pos);
		boolean plant = isPlant(state);
		if (!plant && !isMachine(state)) {
			return City.refuse(player, "Set it on a furnace, a campfire, a brewing stand or a crop.");
		}
		if (!Protection.allow(player, plant ? Protection.Action.PLACE : Protection.Action.CONTAINER, pos)) {
			return false;
		}
		for (SpareMinute act : Act.all(SpareMinute.class)) {
			if (act.level == level && act.pos.equals(pos)) {
				return act.owner != player && City.refuse(player, "A minute is passing there already.");
			}
		}
		String idle = plant ? grows(state) ? null : "It is fully grown." : idle(state, level.getBlockEntity(pos));
		if (idle != null) {
			return City.refuse(player, idle);
		}
		Direction face = player.pick(player.blockInteractionRange() + 1, 0, false) instanceof BlockHitResult hit && hit.getBlockPos().equals(pos) ? hit.getDirection() : Direction.UP;
		new SpareMinute(player, pos.immutable(), state, face).begin();
		return true;
	}

	private static boolean isMachine(BlockState state) {
		return state.getBlock() instanceof AbstractFurnaceBlock || state.getBlock() instanceof BrewingStandBlock || state.getBlock() instanceof CampfireBlock;
	}

	private static boolean isPlant(BlockState state) {
		return state.is(BlockTags.CROPS) || state.getBlock() instanceof NetherWartBlock || state.getBlock() instanceof CocoaBlock || state.getBlock() instanceof SweetBerryBushBlock;
	}

	/** Whether the plant itself still grows. A stem that is done sets a fruit on the block beside it, and the cog leaves other blocks alone. */
	private static boolean grows(BlockState state) {
		return state.isRandomlyTicking() && !(state.getBlock() instanceof StemBlock && state.getValue(StemBlock.AGE) == StemBlock.MAX_AGE);
	}

	/** Why a minute would be wasted there. Null when something is going on. */
	private static @Nullable String idle(BlockState state, @Nullable BlockEntity entity) {
		return switch (entity) {
			case AbstractFurnaceBlockEntity furnace -> furnace.getItem(0).isEmpty() ? "There is nothing in it."
				: !state.getValue(AbstractFurnaceBlock.LIT) && furnace.getItem(1).isEmpty() ? "It has no fuel." : null;
			case BrewingStandBlockEntity stand -> stand.getItem(3).isEmpty() || stand.getItem(0).isEmpty() && stand.getItem(1).isEmpty() && stand.getItem(2).isEmpty()
				? "There is nothing brewing." : null;
			case CampfireBlockEntity fire -> !state.getValue(CampfireBlock.LIT) ? "The fire is out." : fire.getItems().stream().allMatch(ItemStack::isEmpty) ? "There is nothing on the fire." : null;
			case null, default -> "Nothing happens there.";
		};
	}

	/** A place in front of the side the cog is on, with +Z out of it. */
	private Xf on(double turn, double further) {
		Vec3 at = face.getUnitVec3().scale(out + further);
		Xf xf = Xf.at(at);
		xf = face == Direction.UP ? xf.rotX(-90) : face == Direction.DOWN ? xf.rotX(90) : xf.rotY(-face.toYRot());
		return xf.rotZ((float) -turn);
	}

	@Override
	protected boolean step(int age) {
		if (age >= Minute.SHORT || !level.isLoaded(pos)) {
			return false;
		}
		BlockState state = level.getBlockState(pos);
		if (!isMachine(state) && !isPlant(state)) {
			return false;
		}
		if (isPlant(state)) {
			grow(state, age);
		} else {
			run(level, pos, Minute.extra(age));
		}
		look(age);
		return true;
	}

	/** The block's own clock, only faster. What it is may change on the way, as when a furnace goes out. */
	private static void run(ServerLevel level, BlockPos pos, int ticks) {
		for (int i = 0; i < ticks; i++) {
			BlockEntity entity = level.getBlockEntity(pos);
			if (entity == null) {
				return;
			}
			tick(level, pos, level.getBlockState(pos), entity);
		}
	}

	@SuppressWarnings("unchecked")
	private static <T extends BlockEntity> void tick(ServerLevel level, BlockPos pos, BlockState state, T entity) {
		BlockEntityTicker<T> ticker = state.getTicker(level, (BlockEntityType<T>) entity.getType());
		if (ticker != null) {
			ticker.tick(level, pos, state, entity);
		}
	}

	private void grow(BlockState state, int age) {
		if (grown < STEPS && Minute.grows(age, CHANCES) && grows(state)) {
			state.randomTick(level, pos, level.getRandom());
			if (level.getBlockState(pos) != state) {
				grown++;
				level.sendParticles(ParticleTypes.HAPPY_VILLAGER, middle.x, middle.y, middle.z, 8, 0.35, 0.3, 0.35, 0);
				Sfx.play(level, middle, SoundEvents.CROP_PLANTED.value(), 1f, 1.3f);
			}
		}
	}

	private void look(int age) {
		if (age == 1) {
			scene.tween(cog, Parts.own(on(0, 0).scale(size)), 3);
			scene.tween(dial, on(0, -0.06).scale(size * 2.6f), 5);
			Sfx.play(level, middle, SoundEvents.IRON_TRAPDOOR_CLOSE, 0.7f, 1.7f);
			Fx.ring(level, middle.add(face.getUnitVec3().scale(out)), 0.9, BRASS, 10);
		} else if (age >= 4 && age % TWEEN == 0) {
			scene.tween(cog, Parts.own(on(Minute.turn(age + TWEEN), 0).scale(size)), TWEEN);
			scene.tween(dial, on(-Minute.turn(age + TWEEN) / 7, -0.06).scale(size * 2.6f), TWEEN);
		}
		// It ticks faster and faster and slows down again.
		double speed = Minute.passed(age + 1) - Minute.passed(age);
		if (age % (speed > 0.02 ? 2 : speed > 0.01 ? 3 : 5) == 0) {
			Sfx.play(level, middle, SoundEvents.NOTE_BLOCK_HAT.value(), 0.5f, (float) (0.8 + speed * 40));
			Sfx.play(level, middle, SoundEvents.LEVER_CLICK, 0.25f, (float) (1.2 + speed * 24));
		}
		if (age % 3 == 0) {
			Vec3 at = middle.add(face.getUnitVec3().scale(out));
			level.sendParticles(ParticleTypes.WAX_ON, at.x, at.y, at.z, 2, 0.35, 0.35, 0.35, 2);
			double a = Math.toRadians(Minute.turn(age));
			Vec3 hand = face.getAxis() == Direction.Axis.Y ? new Vec3(Math.cos(a), 0, Math.sin(a))
				: face.getClockWise().getUnitVec3().scale(Math.cos(a)).add(0, Math.sin(a), 0);
			Viewers.line(level, at, at.add(hand.scale(0.7)), Viewers.dust(BRASS, 0.8f), 0.14);
		}
	}

	@Override
	protected void end(boolean cut) {
		if (scene.isEnded()) {
			return;
		}
		if (age() > Minute.SHORT) {
			Sfx.play(level, middle, SoundEvents.NOTE_BLOCK_BELL.value(), 1f, 1.6f);
			Sfx.play(level, middle, SoundEvents.EXPERIENCE_ORB_PICKUP, 0.5f, 1.2f);
			Fx.burst(level, middle.add(face.getUnitVec3().scale(out)), 0.9, BRASS, 6, 12, "spark");
		}
		scene.tween(cog, Parts.own(on(180, 0.7).scale(0.02f)), 7);
		scene.tween(dial, on(0, -0.06).scale(0.02f), 5);
		scene.lifetime(scene.age() + 9);
	}
}

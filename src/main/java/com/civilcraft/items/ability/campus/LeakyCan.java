package com.civilcraft.items.ability.campus;

import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.Tooltips;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.items.ability.finds.Finds;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import com.civilcraft.world.protect.Protection.Query;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.BonemealableBlock;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FarmlandBlock;
import net.minecraft.world.level.block.SpreadingSnowyBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Leaky Can: wets five by five blocks of a field, helps what grows there along a little and puts out what burns there. It is filled at any water. */
final class LeakyCan {
	static final int FULL = 16;
	private static final int WIDE = 2;
	private static final String WATER = "water";
	/** How often the game looks at each plant for growing. Once would be what a minute of waiting does. */
	private static final int LOOKS = 2;

	private LeakyCan() {
	}

	static void init() {
		Tooltips.addSection(Tooltips.LORE - 1, (stack, item, viewer, out) -> {
			if (item.id().equals(Campus.CAN)) {
				int left = left(stack);
				out.add(Txt.of(left == 0 ? "&7It is empty." : "&7Water in it: &f" + left + " &7of &f" + FULL));
			}
		});
	}

	static int left(ItemStack can) {
		return ItemData.of(can).extra().getIntOr(WATER, 0);
	}

	static boolean pour(AbilityUse use) {
		ServerPlayer player = use.player();
		ServerLevel level = use.level();
		ItemStack can = use.stack();
		if (player.pick(player.blockInteractionRange(), 1, true) instanceof BlockHitResult wet && wet.getType() == HitResult.Type.BLOCK
			&& (level.getFluidState(wet.getBlockPos()).is(FluidTags.WATER) || level.getBlockState(wet.getBlockPos()).is(Blocks.WATER_CAULDRON))) {
			if (left(can) >= FULL) {
				return City.refuse(player, "It is full.");
			}
			ItemData.editExtra(can, tag -> tag.putInt(WATER, FULL));
			Sfx.play(level, wet.getLocation(), SoundEvents.BUCKET_FILL, 1f, 0.9f);
			City.tell(player, "&fFull. &7Some of it is on your shoes already.");
			return true;
		}
		BlockHitResult hit = Finds.aimed(player);
		if (hit == null) {
			return City.refuse(player, "Point at the ground you want to water.");
		}
		if (left(can) <= 0) {
			return City.refuse(player, "It is empty. Click some water with it.");
		}
		BlockPos middle = hit.getBlockPos();
		if (!Protection.allow(player, Action.PLACE, middle)) {
			return false;
		}
		int water = left(can) - 1;
		ItemData.editExtra(can, tag -> tag.putInt(WATER, water));
		soak(player, middle);
		show(level, player, Vec3.atCenterOf(middle).add(0, hit.getDirection() == Direction.UP ? 0.55 : 0, 0));
		City.tell(player, water == 0 ? "&7That was the last of it." : "&f" + water + " &7left in it");
		return true;
	}

	/** Wets the field round a block and gives what stands on it a chance to grow. */
	private static void soak(ServerPlayer player, BlockPos middle) {
		ServerLevel level = player.level();
		RandomSource random = level.getRandom();
		for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-WIDE, -1, -WIDE), middle.offset(WIDE, 1, WIDE))) {
			BlockState state = level.getBlockState(pos);
			boolean fire = state.is(BlockTags.FIRE);
			if (!fire && !(state.getBlock() instanceof FarmlandBlock) && !grows(state) || Protection.evaluate(Query.block(Action.PLACE, player, pos)).denied()) {
				continue;
			}
			if (fire) {
				level.removeBlock(pos, false);
				Sfx.play(level, Vec3.atCenterOf(pos), SoundEvents.FIRE_EXTINGUISH, 0.5f, 1.4f);
			} else if (state.getBlock() instanceof FarmlandBlock) {
				if (state.getValue(FarmlandBlock.MOISTURE) < FarmlandBlock.MAX_MOISTURE) {
					level.setBlock(pos, state.setValue(FarmlandBlock.MOISTURE, FarmlandBlock.MAX_MOISTURE), Block.UPDATE_CLIENTS);
				}
			}
		}
		// Only now, so that everything already stands in wet ground.
		for (BlockPos pos : BlockPos.betweenClosed(middle.offset(-WIDE, -1, -WIDE), middle.offset(WIDE, 1, WIDE))) {
			if (!grows(level.getBlockState(pos)) || Protection.evaluate(Query.block(Action.PLACE, player, pos)).denied()) {
				continue;
			}
			BlockPos plant = pos.immutable();
			BlockState before = level.getBlockState(plant);
			for (int i = 0; i < LOOKS && grows(level.getBlockState(plant)); i++) {
				level.getBlockState(plant).randomTick(level, plant, random);
			}
			if (level.getBlockState(plant) != before) {
				level.sendParticles(ParticleTypes.HAPPY_VILLAGER, plant.getX() + 0.5, plant.getY() + 0.4, plant.getZ() + 0.5, 3, 0.25, 0.2, 0.25, 0);
			}
		}
		for (Entity body : level.getEntities((Entity) null, new AABB(middle).inflate(WIDE, 1.5, WIDE), Entity::isOnFire)) {
			body.clearFire();
		}
	}

	/** Plants that grow by themselves. Grass that spreads over the ground is not one of them. */
	static boolean grows(BlockState state) {
		return state.isRandomlyTicking() && state.getBlock() instanceof BonemealableBlock && !(state.getBlock() instanceof SpreadingSnowyBlock);
	}

	private static void show(ServerLevel level, ServerPlayer player, Vec3 at) {
		Vec3 spout = player.getEyePosition().add(player.getLookAngle().scale(0.9)).add(0, -0.35, 0);
		level.sendParticles(ParticleTypes.FALLING_WATER, spout.x, spout.y, spout.z, 8, 0.12, 0.06, 0.12, 0);
		level.sendParticles(ParticleTypes.FALLING_WATER, at.x, at.y + 1.3, at.z, 45, WIDE * 0.55, 0.25, WIDE * 0.55, 0);
		level.sendParticles(ParticleTypes.SPLASH, at.x, at.y + 0.1, at.z, 60, WIDE * 0.55, 0.05, WIDE * 0.55, 0.1);
		Sfx.play(level, at, SoundEvents.WEATHER_RAIN, 0.7f, 1.3f);
		Sfx.play(level, at, SoundEvents.BUCKET_EMPTY, 0.35f, 1.6f);
	}
}

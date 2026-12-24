package com.civilcraft.items.ability.finds;

import com.civilcraft.CivilCraft;
import com.civilcraft.core.text.Txt;
import com.civilcraft.items.AbilityUse;
import com.civilcraft.items.CustomItems;
import com.civilcraft.items.ItemData;
import com.civilcraft.items.Tooltips;
import com.civilcraft.items.ability.Clicks;
import com.civilcraft.items.ability.city.City;
import com.civilcraft.vfx.Sfx;
import com.civilcraft.world.protect.Protection;
import com.civilcraft.world.protect.Protection.Action;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import net.minecraft.commands.arguments.blocks.BlockStateParser;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.RandomizableContainer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.ChestType;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import org.jspecify.annotations.Nullable;

/**
 * This Way Up: a lifting strap that takes up a chest, a barrel or a furnace with everything in it and sets it down somewhere else. What it
 * holds is written on the strap itself, so whoever has the strap has the chest. It only works where its holder may break and build.
 */
final class Strap {
	private static final String LOAD = "load";
	private static final String BLOCK = "load_block";
	private static final String NAME = "load_name";
	private static final String STACKS = "load_stacks";
	/** What a load is written down with at most. A chest full of written books would be more than a player's own file should carry. */
	private static final int MOST_BYTES = 400_000;

	private Strap() {
	}

	static void init() {
		Clicks.over(Finds.STRAP, (level, pos) -> level.getBlockEntity(pos) instanceof BaseContainerBlockEntity);
		Tooltips.addSection(Tooltips.LORE - 1, (stack, item, viewer, out) -> {
			if (item.id().equals(Finds.STRAP)) {
				CompoundTag extra = ItemData.of(stack).extra();
				int stacks = extra.getIntOr(STACKS, 0);
				out.add(Txt.of(!loaded(stack) ? "&7It holds nothing." : "&7It holds: &f" + extra.getStringOr(NAME, "something")
					+ (stacks == 0 ? " &7and that is empty" : " &7with &f" + stacks + (stacks == 1 ? " &7stack in it" : " &7stacks in it"))));
			}
		});
	}

	static boolean loaded(ItemStack strap) {
		return ItemData.of(strap).extra().contains(LOAD);
	}

	static boolean use(AbilityUse use) {
		ServerPlayer player = use.player();
		if (loaded(use.stack())) {
			return setDown(player, use.stack());
		}
		BlockPos pos = use.context().block();
		return pos == null ? City.refuse(player, "Click a chest, a barrel or a furnace with it.") : lift(player, use.stack(), pos);
	}

	private static boolean lift(ServerPlayer player, ItemStack strap, BlockPos pos) {
		ServerLevel level = player.level();
		BlockState state = level.getBlockState(pos);
		if (!(level.getBlockEntity(pos) instanceof BaseContainerBlockEntity box) || !"minecraft".equals(BuiltInRegistries.BLOCK.getKey(state.getBlock()).getNamespace())) {
			return City.refuse(player, "It will not go round that.");
		}
		if (!Protection.allow(player, Action.BREAK, pos) || !Protection.allow(player, Action.CONTAINER, pos)) {
			return false;
		}
		if (box instanceof RandomizableContainer random && random.getLootTable() != null) {
			return City.refuse(player, "Nobody has opened that yet.");
		}
		if (!box.canOpen(player)) {
			return false;
		}
		int stacks = 0;
		for (int slot = 0; slot < box.getContainerSize(); slot++) {
			ItemStack inside = box.getItem(slot);
			if (inside.isEmpty()) {
				continue;
			}
			stacks++;
			if (Finds.STRAP.equals(CustomItems.idOf(inside)) && loaded(inside)) {
				return City.refuse(player, "There is a loaded strap in there. One is enough.");
			}
		}
		CompoundTag load = box.saveWithoutMetadata(level.registryAccess());
		if (load.sizeInBytes() > MOST_BYTES) {
			return City.refuse(player, "It is too heavy.");
		}
		String name = box.getName().getString(), block = BlockStateParser.serialize(state);
		int count = stacks;
		// Out of the world first and only then onto the strap, so that nothing is ever in both. A furnace must not pay out the experience it
		// has saved up either, because that goes along with it.
		box.clearContent();
		BlockState left = state.getFluidState().is(Fluids.WATER) ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState();
		level.setBlock(pos, left, Block.UPDATE_ALL | Block.UPDATE_SKIP_BLOCK_ENTITY_SIDEEFFECTS);
		ItemData.editExtra(strap, tag -> {
			tag.put(LOAD, load);
			tag.putString(BLOCK, block);
			tag.putString(NAME, name);
			tag.putInt(STACKS, count);
		});
		strap.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true);
		Sfx.play(level, Vec3.atCenterOf(pos), SoundEvents.ARMOR_EQUIP_LEATHER.value(), 1.2f, 0.7f);
		Sfx.play(level, Vec3.atCenterOf(pos), SoundEvents.CHEST_CLOSE, 0.6f, 1.3f);
		City.tell(player, "&f" + name + " &7is on the strap. Click again to set it down.");
		return true;
	}

	private static boolean setDown(ServerPlayer player, ItemStack strap) {
		ServerLevel level = player.level();
		BlockHitResult hit = Finds.aimed(player);
		if (hit == null) {
			return City.refuse(player, "Point at where it should stand.");
		}
		BlockPos cell = level.getBlockState(hit.getBlockPos()).canBeReplaced() ? hit.getBlockPos() : hit.getBlockPos().relative(hit.getDirection());
		if (!level.isInWorldBounds(cell) || !level.getBlockState(cell).canBeReplaced() || Loans.isOut(level, cell)) {
			return City.refuse(player, "Something is in the way.");
		}
		if (!Protection.allow(player, Action.PLACE, cell)) {
			return false;
		}
		CompoundTag extra = ItemData.of(strap).extra();
		BlockState state = turned(level, player, cell, extra.getStringOr(BLOCK, ""));
		if (state == null) {
			return City.refuse(player, "The strap will not let go of it.");
		}
		if (!level.isUnobstructed(state, cell, CollisionContext.empty())) {
			return City.refuse(player, "Somebody is in the way.");
		}
		CompoundTag load = extra.getCompoundOrEmpty(LOAD).copy();
		String name = extra.getStringOr(NAME, "It");
		level.setBlock(cell, state, Block.UPDATE_ALL);
		BlockEntity box = level.getBlockEntity(cell);
		if (box == null) {
			level.removeBlock(cell, false);
			return City.refuse(player, "The strap will not let go of it.");
		}
		// Off the strap first and only then into the world.
		ItemData.editExtra(strap, tag -> {
			tag.remove(LOAD);
			tag.remove(BLOCK);
			tag.remove(NAME);
			tag.remove(STACKS);
		});
		strap.remove(DataComponents.ENCHANTMENT_GLINT_OVERRIDE);
		box.loadWithComponents(TagValueInput.create(ProblemReporter.DISCARDING, level.registryAccess(), load));
		box.setChanged();
		level.sendBlockUpdated(cell, state, state, Block.UPDATE_CLIENTS);
		Sfx.play(level, Vec3.atCenterOf(cell), City.sound("block.wood.place"), 1f, 0.7f);
		City.tell(player, "&f" + name + " &7is down.");
		return true;
	}

	/** The block as it would stand if its holder had placed it here: turned to them, on its own and as wet as the place is. */
	private static @Nullable BlockState turned(ServerLevel level, ServerPlayer player, BlockPos cell, String text) {
		BlockState state;
		try {
			state = BlockStateParser.parseForBlock(level.holderLookup(Registries.BLOCK), text, false).blockState();
		} catch (CommandSyntaxException e) {
			CivilCraft.LOGGER.warn("A strap held a block the game does not know: {}", text);
			return null;
		}
		return state.trySetValue(ChestBlock.TYPE, ChestType.SINGLE)
			.trySetValue(BlockStateProperties.HORIZONTAL_FACING, player.getDirection().getOpposite())
			.trySetValue(BlockStateProperties.FACING, player.getNearestViewDirection().getOpposite())
			.trySetValue(BlockStateProperties.WATERLOGGED, level.getFluidState(cell).is(Fluids.WATER));
	}
}

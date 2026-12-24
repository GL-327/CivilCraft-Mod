package com.civilcraft.world.structure;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.network.Filterable;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LecternBlock;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.entity.LecternBlockEntity;

/** What somebody wrote and left behind, open on a lectern. */
public final class Notes {
	private Notes() {
	}

	/** Puts a lectern with the note on it. {@code turn} is how the structure it belongs to is turned. */
	public static void put(LevelAccessor level, BlockPos pos, StructureSpec.NoteMarker note, Rotation turn) {
		Direction named = Direction.byName(note.facing());
		Direction facing = turn.rotate(named == null || !named.getAxis().isHorizontal() ? Direction.NORTH : named);
		level.setBlock(pos, Blocks.LECTERN.defaultBlockState().setValue(LecternBlock.FACING, facing).setValue(LecternBlock.HAS_BOOK, true), Block.UPDATE_CLIENTS);
		if (level.getBlockEntity(pos) instanceof LecternBlockEntity lectern) {
			lectern.setBook(book(note.title(), note.pages()));
		}
	}

	public static ItemStack book(String title, List<String> pages) {
		ItemStack stack = new ItemStack(Items.WRITTEN_BOOK);
		List<Filterable<Component>> text = pages.stream().map(page -> Filterable.passThrough((Component) Component.literal(page))).toList();
		stack.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough(title.length() > 32 ? title.substring(0, 32) : title),
			"unsigned", 0, text, true));
		stack.set(DataComponents.CUSTOM_NAME, com.civilcraft.core.text.Txt.of("&f" + title));
		return stack;
	}
}

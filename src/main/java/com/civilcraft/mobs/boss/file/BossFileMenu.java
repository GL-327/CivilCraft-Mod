package com.civilcraft.mobs.boss.file;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Layout;
import com.civilcraft.core.gui.Menu;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Items;

/** The boss files a player has been read, from the bestiary. A click reads one again in chat. */
public final class BossFileMenu extends Menu {
	private static final int PAGE = 20;

	private int page;

	private BossFileMenu(ServerPlayer player) {
		super(player, "&8Boss files", Layout.height(PAGE));
	}

	public static void open(ServerPlayer player) {
		new BossFileMenu(player).open();
	}

	@Override
	protected void draw() {
		List<BossFile> files = new ArrayList<>();
		for (String id : BossPrefs.seenIds(player)) {
			BossFile file = BossFiles.get(id);
			if (file != null) {
				files.add(file);
			}
		}
		files.sort((a, b) -> a.folk().compareTo(b.folk()));
		int from = page * PAGE, to = Math.min(files.size(), from + PAGE);
		int[] slots = Layout.grid(1, Math.max(0, to - from));
		for (int i = 0; i < slots.length; i++) {
			BossFile file = files.get(from + i);
			List<String> lore = new ArrayList<>();
			lore.add("&7" + file.record());
			lore.add("&8" + file.lines().size() + " lines. Click to read it again.");
			set(slots[i], Icon.of(Items.WRITTEN_BOOK).name("&6" + file.folk()).lore(lore), () -> Briefing.send(player, file));
		}
		if (page > 0) {
			set(bottom(3), Icon.of(Items.ARROW).name("&ePrevious"), () -> {
				page--;
				refresh();
			});
		}
		if (to < files.size()) {
			set(bottom(5), Icon.of(Items.ARROW).name("&eNext"), () -> {
				page++;
				refresh();
			});
		}
	}
}

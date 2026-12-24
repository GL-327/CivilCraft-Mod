package com.civilcraft.tutorial;

import com.civilcraft.core.gui.Confirm;
import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Layout;
import com.civilcraft.core.gui.Lore;
import com.civilcraft.core.gui.Menu;
import com.civilcraft.vfx.Viewers;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;

/**
 * {@code /tutorial}: the buttons for the walk. Somebody on it can hear their step again, pass over it, go back, stop or be taken to
 * where it happens. Anybody can start it, take one part of it again or open the guide.
 */
final class TutorialMenu extends Menu {
	/** An item for each of {@link Steps#CHAPTERS}, in their order. */
	private static final List<Item> CHAPTER_ICONS = List.of(Items.FILLED_MAP, Items.COMPASS, Items.EMERALD, Items.IRON_SWORD, Items.BELL, Items.CAKE, Items.LODESTONE);

	private record Button(Item item, String name, String about, Consumer<ServerPlayer> press) {
	}

	private TutorialMenu(ServerPlayer player) {
		super(player, "&8Tutorial", 6);
	}

	static void open(ServerPlayer player) {
		new TutorialMenu(player).open();
	}

	@Override
	protected void draw() {
		TutorialData data = Tutorial.data(player);
		set(4, status(data));
		List<Button> buttons = buttons(data);
		int[] slots = Layout.row(1, buttons.size());
		for (int i = 0; i < slots.length; i++) {
			Button each = buttons.get(i);
			button(slots[i], Icon.of(each.item).name("&b" + each.name).lore(Lore.wrap("&7", each.about)), () -> press(each));
		}
		set(22, Icon.gui("info").name("&fOne part of it again").lore(Lore.wrap("&7", "The buttons below start the walk at one of its parts.")));
		int[] chapters = Layout.grid(3, Steps.CHAPTERS.size());
		for (int i = 0; i < chapters.length; i++) {
			Steps.Chapter chapter = Steps.CHAPTERS.get(i);
			set(chapters[i], Icon.of(CHAPTER_ICONS.get(i % CHAPTER_ICONS.size())).name("&d" + chapter.name()).lore(Lore.wrap("&7", chapter.about())), () -> start(data, chapter));
		}
		set(bottom(4), Icon.of(Items.KNOWLEDGE_BOOK).name("&aThe guide").lore(Lore.wrap("&7", "Everything to look up, a page to a subject. /guide opens it too.")),
			() -> GuideMenu.open(player));
	}

	private Icon status(TutorialData data) {
		Icon icon = Icon.of(Items.LECTERN);
		if (Flow.running(data)) {
			Step step = Flow.current(data);
			return icon.name("&fStep " + (Steps.indexOf(step.id()) + 1) + " of " + Steps.ALL.size()).lore("&7Now: &f" + Words.fill(step.hint(), Viewers.bedrock(player)));
		}
		if (Flow.paused(data)) {
			return icon.name("&fStopped for now").lore("&7Next: &f" + Words.fill(Flow.current(data).hint(), Viewers.bedrock(player)));
		}
		return icon.name("&fThe walk").lore(Lore.wrap("&7", "It shows you round the Capitol one thing at a time and takes about a quarter of an hour."));
	}

	/** Never more than a row holds. */
	private static List<Button> buttons(TutorialData data) {
		List<Button> out = new ArrayList<>();
		if (Flow.running(data)) {
			out.add(new Button(Items.WRITABLE_BOOK, "Say it again", "Reads this step out once more and sets it up afresh.", Tutorial::go));
			out.add(new Button(Items.ARROW, "Skip this step", "Goes on to the next one.", Tutorial::next));
			out.add(new Button(Items.CLOCK, "Go back a step", "Does the one before once more.", Tutorial::back));
			out.add(new Button(Items.ENDER_PEARL, "Take me there", "Brings you back to the walk when you have strayed.", Tutorial::bringBack));
			out.add(new Button(Items.BED.white(), "Stop for now", "Your place is kept. Carry on whenever you like.", Tutorial::pause));
		} else if (Flow.paused(data)) {
			out.add(new Button(Items.WRITABLE_BOOK, "Carry on", "Goes on from where you stopped.", Tutorial::go));
		} else {
			out.add(new Button(Items.WRITABLE_BOOK, "Start the walk", "From the first step on.", Tutorial::go));
		}
		return out;
	}

	/** The menu goes first, so the line a button brings can be read. */
	private void press(Button button) {
		close();
		button.press.accept(player);
	}

	/** Somebody in the middle of the walk is asked first, since they lose their place in it. */
	private void start(TutorialData data, Steps.Chapter chapter) {
		if (Flow.running(data) || Flow.paused(data)) {
			Confirm.ask(player, "&8Leave this step?", Icon.of(Items.FILLED_MAP).name("&f" + chapter.name()).lore(Lore.wrap("&7", "The walk goes on from there.")),
				() -> Tutorial.begin(player, chapter.step()));
			return;
		}
		close();
		Tutorial.begin(player, chapter.step());
	}
}

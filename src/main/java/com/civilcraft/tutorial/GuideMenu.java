package com.civilcraft.tutorial;

import com.civilcraft.core.gui.Icon;
import com.civilcraft.core.gui.Lore;
import com.civilcraft.core.gui.PagedMenu;
import com.civilcraft.core.guide.Changelog;
import com.civilcraft.core.text.Txt;
import com.civilcraft.tutorial.GuideBook.Topic;
import com.civilcraft.vfx.Viewers;
import eu.pb4.sgui.api.ClickType;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.network.chat.ClickEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * {@code /guide}: the topics of {@link GuideBook} as a page of icons. Opening one writes it in chat, where a phone can read it and
 * where it stays while the thing it speaks of is tried. {@code /news} is the same page about what the newest version brought.
 */
final class GuideMenu extends PagedMenu<Topic> {
	private static final String GUIDE = "/guide", NEWS = "/news";

	private final List<Topic> topics;
	/** The command that opens this page again. */
	private final String page;

	private GuideMenu(ServerPlayer player, String title, List<Topic> topics, String page) {
		super(player, title);
		this.topics = topics;
		this.page = page;
	}

	static void open(ServerPlayer player) {
		new GuideMenu(player, "&8Guide", GuideBook.TOPICS, GUIDE).open();
	}

	static void news(ServerPlayer player) {
		new GuideMenu(player, "&8What is new", news(), NEWS).open();
	}

	static List<Topic> news() {
		return Changelog.topics().stream().map(each -> new Topic(each.title(), each.item(), each.title(), each.command(), each.lines())).toList();
	}

	@Override
	protected List<Topic> entries() {
		return topics;
	}

	@Override
	protected boolean searchable() {
		return true;
	}

	@Override
	protected String searchText(Topic topic) {
		return topic.title() + " " + String.join(" ", topic.lines());
	}

	@Override
	protected Icon icon(Topic topic) {
		List<String> lore = new ArrayList<>();
		for (String line : topic.lines()) {
			lore.addAll(Lore.wrap("&7", Lines.fill(player, line, "")));
		}
		lore.add("");
		lore.add("&e" + Words.fill("{Click} to keep it in chat", Viewers.bedrock(player)));
		ItemStack stack = TutorialAuction.stack(topic.item());
		return (stack == null ? Icon.of(Items.BOOK) : Icon.plain(stack)).name("&b" + topic.title()).lore(lore);
	}

	@Override
	protected void clicked(Topic topic, ClickType click) {
		close();
		tell(player, topic, page);
	}

	/** Writes a topic in chat. The command under it can be clicked where a client allows that and typed everywhere. */
	static void tell(ServerPlayer player, Topic topic) {
		tell(player, topic, GUIDE);
	}

	private static void tell(ServerPlayer player, Topic topic, String page) {
		MutableComponent text = Component.empty().append(Txt.of("&b&l" + topic.title()));
		for (String line : topic.lines()) {
			text.append("\n").append(Component.literal(Lines.fill(player, line, "")));
		}
		if (!topic.command().isEmpty()) {
			String command = "/" + topic.command();
			text.append("\n").append(Txt.of("&7Open it: &e" + command).copy().withStyle(style -> style.withClickEvent(new ClickEvent.RunCommand(command))));
		}
		text.append("\n").append(Txt.of("&8More: " + page).copy().withStyle(style -> style.withClickEvent(new ClickEvent.RunCommand(page))));
		player.sendSystemMessage(text);
	}
}

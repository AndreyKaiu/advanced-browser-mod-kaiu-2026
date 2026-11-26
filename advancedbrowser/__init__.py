# -*- coding: utf-8 -*-
# Version: 4.0.4b
# See github page to report issues or to contribute:
# https://github.com/AndreyKaiu/advanced-browser-mod-kaiu-2026
#
# Original author code:
# https://github.com/hssm/advanced-browser

from __future__ import annotations # to make it work | in old anki on Python 3.9

# Advanced Browser modules
from . import basic_fields, config, advanced_fields, note_fields
from .core import AdvancedBrowser
import anki.lang
import re
from aqt import mw
from aqt.qt import QFontMetrics
from .localization.lang import set_lang
from aqt.utils import (showText, showInfo, tooltip) 
from .config import getCardInfoDialogAlwaysOnTop
from .config import getShowNoteCounts
from .config import getDoNotDisplayDeckCurrent

from .localization.lang import q

config = mw.addonManager.getConfig(__name__)
lng = config.get("Language", "")

if lng == "":
    current_language = anki.lang.current_lang #en, pr-BR, en-GB, ru and the like
    sl = set_lang(current_language)
    if not sl:
        text = f"""ERROR ADVANCEDBROWSER! The file '{current_language+".lng"}' was not found or the file's contents could not be loaded correctly."""
        print(text)
        sl = set_lang("en")        
        if not sl:            
            tooltip(text)       
else:
    sl = set_lang(lng)
    if not sl:
        sl = set_lang("en")
        text = f"""ERROR ADVANCEDBROWSER! The file '{lng+".lng"}' was not found or the file's contents could not be loaded correctly."""
        tooltip(text)


from aqt import mw
from aqt.qt import *
from aqt.qt import QTimer, QAction
from aqt.browser import Browser


# Low-level Qt classes (layout engine) take like this
try:
    from PyQt6.QtWidgets import QAbstractItemView, QFrame, QStyle, QLabel, QHBoxLayout, QVBoxLayout, QLayout, QWidgetItem, QSpacerItem, QSizePolicy, QDialogButtonBox
    from PyQt6.QtCore import QRect, QPoint, QSize
    from PyQt6.QtGui import QShortcut, QKeySequence
    QMessageBox_Warning = QMessageBox.Icon.Warning
    QMessageBox_Ok = QMessageBox.StandardButton.Ok
    QMessageBox_Cancel = QMessageBox.StandardButton.Cancel    
    Qt_Tool = Qt.WindowType.Tool
    Qt_NonModal = Qt.WindowModality.NonModal
    pyqt_version = "PyQt6"
except ImportError:
    from PyQt5.QtWidgets import QAbstractItemView, QFrame, QStyle, QLabel, QHBoxLayout, QVBoxLayout, QLayout, QWidgetItem, QSpacerItem, QSizePolicy, QDialogButtonBox
    from PyQt5.QtCore import QRect, QPoint, QSize
    from PyQ5.QtGui import QShortcut, QKeySequence
    QMessageBox_Warning = QMessageBox.Warning
    QMessageBox_Ok = QMessageBox.Ok
    QMessageBox_Cancel = QMessageBox.Cancel
    Qt_Tool = Qt.Tool
    Qt_NonModal = Qt.NonModal
    pyqt_version = "PyQt5"
   


# ========== ⬇⬇⬇⬇⬇ CardInfoDialogAlwaysOnTop ⬇⬇⬇⬇⬇ ==========
import aqt.browser.card_info

# Preserving the original classes
OriginalCardInfoDialog = aqt.browser.card_info.CardInfoDialog
OriginalCardInfoManager = aqt.browser.card_info.CardInfoManager
OriginalBrowserCardInfo = aqt.browser.card_info.BrowserCardInfo
OriginalReviewerCardInfo = aqt.browser.card_info.ReviewerCardInfo 
OriginaPreviousReviewerCardInfo = aqt.browser.card_info.PreviousReviewerCardInfo 


class ToolOnlyCardInfoDialog(OriginalCardInfoDialog):
    """Dialog that is only on top of the parent (via Tool)"""

    def __init__(self, parent, mw, card, on_close=None, geometry_key=None, window_title=None):
        # print(f"ToolOnlyCardInfoDialog: parent={parent}")

        if not getCardInfoDialogAlwaysOnTop():
            super().__init__(parent, mw, card, on_close, geometry_key, window_title)
            self.setMinimumSize(100, 100)  # Changing the minimum size
        else:
                # If parent is None, use the main window
            if parent is None:
                parent = mw
                # print("  parent was None, use mw")

            super().__init__(parent, mw, card, on_close, geometry_key, window_title)                
            self.setMinimumSize(100, 100)  # Changing the minimum size
            
            print("getCardInfoDialogAlwaysOnTop 1")      
            # Getting the current flags
            flags = self.windowFlags()
            
            # In PyQt6 constants are in Qt.WindowType
            # We remove modality through WindowModality, and not through flags
            self.setWindowModality(Qt_NonModal)
            
            # Add a Tool (this is guaranteed to be on top of the parent)
            # But make sure it doesn't conflict with other flags
            if not (flags & Qt_Tool):
                flags |= Qt_Tool
            
            # DO NOT add WindowStaysOnTopHint -it does it on top of ALL
            
            self.setWindowFlags(flags)
            
            # Important: set the attribute for correct behavior
            self.setAttribute(Qt.WidgetAttribute.WA_AlwaysShowToolTips, True)
            
            # We show
            self.show()
            
            # Raise above the parent
            self.raise_()   
       
               
        

class ToolOnlyCardInfoManager(OriginalCardInfoManager):
    """Manager for dialogue with Tool"""

    def __init__(self, mw, geometry_key, window_title):
        super().__init__(mw, geometry_key, window_title)
        self._dialog = None
        self._browser_window = None

    def set_browser_window(self, browser_window):
        """Save the link to the browser window"""
        self._browser_window = browser_window
        
    def show(self) -> None:
        """Show the window only when called explicitly"""
        if not getCardInfoDialogAlwaysOnTop():
            if self._dialog:
                self._dialog.activateWindow()
                self._dialog.raise_()
            else:
                self._dialog = OriginalCardInfoDialog(
                    None,
                    self.mw,
                    self._card,
                    self._on_close,
                    self.geometry_key,
                    self.window_title,
                )
        else:
            print("getCardInfoDialogAlwaysOnTop 2")     
            # Determining the parent
            if self._browser_window and self._browser_window.isVisible():
                parent = self._browser_window
                # print(f"  use the browser window:{parent}")
            else:
                parent = mw.app.activeWindow() or mw
                # print(f"  parent={parent}")
        
            if self._dialog:
                print("getCardInfoDialogAlwaysOnTop 3")  
                try:
                    if self._dialog.isVisible():
                        self._dialog.raise_()
                    else:
                        self._dialog.show()
                except:
                    self._dialog = None
                    self.show()
            else:
                print("getCardInfoDialogAlwaysOnTop 4")          
                self._dialog = ToolOnlyCardInfoDialog(
                    parent,
                    self.mw,
                    self._card,
                    self._on_close,
                    self.geometry_key,
                    self.window_title,
                )


    def set_card(self, card):
        """We only update the map, DO NOT show the window automatically"""
        if not getCardInfoDialogAlwaysOnTop():
            self._card = card
            if self._dialog:
                self._dialog.update_card(card.id if card else None)
        else:                
            self._card = card
            if self._dialog:
                try:
                    self._dialog.update_card(card.id if card else None)
                    # DO NOT call raise_() automatically
                except:
                    self._dialog = None


class ToolBrowserCardInfo(ToolOnlyCardInfoManager):
    def __init__(self, mw: aqt.AnkiQt):
        super().__init__(
            mw,
            "revlog",
            without_unicode_isolation(
                tr.card_stats_current_card(context=tr.qt_misc_browse())
            ),
        )

class ToolReviewerCardInfo(ToolOnlyCardInfoManager):
    def __init__(self, mw: aqt.AnkiQt):
        super().__init__(
            mw,
            "reviewerCardInfo",
            without_unicode_isolation(
                tr.card_stats_current_card(context=tr.decks_study())
            ),
        )


class ToolPreviousReviewerCardInfo(ToolOnlyCardInfoManager):
    def __init__(self, mw: aqt.AnkiQt):
        super().__init__(
            mw,
            "previousReviewerCardInfo",
            without_unicode_isolation(
                tr.card_stats_previous_card(context=tr.decks_study())
            ),
        )



def patch_card_info():
    """Replacing classes"""       
    aqt.browser.card_info.CardInfoDialog = ToolOnlyCardInfoDialog
    aqt.browser.card_info.CardInfoManager = ToolOnlyCardInfoManager
    aqt.browser.card_info.BrowserCardInfo = ToolBrowserCardInfo
    aqt.browser.card_info.ReviewerCardInfo = ToolReviewerCardInfo    
    aqt.browser.card_info.PreviousReviewerCardInfo = ToolPreviousReviewerCardInfo
    
    # tooltip("✅ CardInfo: only on top of parent (Tool)")

# I will patch
patch_card_info()



original_init = Browser.__init__

def patched_init(self, *args, **kwargs):

    original_init(self, *args, **kwargs)

    if getCardInfoDialogAlwaysOnTop():
        # Create the correct BrowserCardInfo with the necessary parameters
        from anki.lang import without_unicode_isolation
        from aqt import tr

        # Close the old one if there is one
        if hasattr(self, '_card_info') and self._card_info:
            try:
                self._card_info.close()
            except:
                pass

        # Create a new one with the correct parameters
        self._card_info = ToolOnlyCardInfoManager(
            self.mw,
            "revlog",
            without_unicode_isolation(
                tr.card_stats_current_card(context=tr.qt_misc_browse())
            )
        )

        # Save the link to the browser window
        self._card_info.set_browser_window(self)

# ========== ⬆⬆⬆⬆⬆ CardInfoDialogAlwaysOnTop ⬆⬆⬆⬆⬆ ==========

    # We are waiting for complete initialization
    QTimer.singleShot(50, lambda: self.setup_double_click_handler())
    
    toggle_action = self.findChild(QAction, "actionToggleSidebar")
    if toggle_action:
        toggle_action.setShortcut(QKeySequence("Ctrl+Alt+R"))

    # align not to the center, but to the left, it’s more convenient and cuts off the edges when the name is long
    try:
        view = self.table._view
        header = view.horizontalHeader()
        model = view.model()        
        if pyqt_version == "PyQt6":            
            header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        else:            
            header.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        header.update()
    
    except Exception as e:
        print(f"Error updating alignment of column: {e}")



Browser.__init__ = patched_init





original_update_history = Browser.update_history
def patched_update_history(self) -> None:
        assert self.mw.pm.profile is not None

        sh = self.mw.pm.profile.get("searchHistory", [])
        if self._lastSearchTxt in sh:
            sh.remove(self._lastSearchTxt)
        sh.insert(0, self._lastSearchTxt)
        sh = sh[:100] # :30 a little
        self.form.searchEdit.clear()
        self.form.searchEdit.addItems(sh)
        self.mw.pm.profile["searchHistory"] = sh
Browser.update_history = patched_update_history




from aqt.browser.table import Table
from collections.abc import Callable, Sequence


original_search = Table.search
def patched_search(self, txt: str) -> None:
    try:
        if txt == "":
            txt = "deck:*"
        txt2 = txt
        if hasattr(self.browser, '_label_request') and self.browser._label_request:
            label = self.browser._label_request

            metrics = QFontMetrics(label.font())

            if metrics.horizontalAdvance(txt) > label.width():

                visible_chars = max(10, int(len(txt) * label.width() /
                                            metrics.horizontalAdvance(txt)))

                start_len = int(visible_chars * 0.45)
                end_len = int(visible_chars * 0.50)

                txt2 = f"{txt[:start_len]}...{txt[-end_len:]}"
                label.setToolTip(txt)
            else:
                label.setToolTip("")

            label.setText(txt2)
            

    except:
        pass


    def transform_search_string(Z):
        """
        Converts the search string Z according to the rules:      
        1. $:aaa → re:a[\u0300-\u036F]*(<[^>]*>)*a[\u0300-\u036F]*(<[^>]*>)*a[\u0300-\u036F]*"
        2. "$:aaa bbb" → "re:a[\u0300-\u036F]*(<[^>]*>)*a[\u0300-\u036F]*(<[^>]*>)*a[\u0300-\u036F]*(<[^>]*>)* bbb"
        3. $(aaa) → a[\u0300-\u036F]*(<[^>]*>)*a[\u0300-\u036F]*(<[^>]*>)*a[\u0300-\u036F]*        
        """
        
        flag_rp = False
        result = Z
        
        # Symbols that are considered punctuation marks (we do not process them)
        punctuation = r'.,!?:;"\'`~@#$%^&*()\[\]{}\\|/<>+-='
        
        def is_punctuation(char):
            """Checks whether a character is a punctuation mark."""
            return char in punctuation
        
        def transform_pattern_content(content):
            """Converts the contents of the pattern (for $: and $(...))."""
            transformed = []
            
            i = 0
            while i < len(content):
                char = content[i]
                
                if char.isspace():
                    #Leave spaces as is
                    transformed.append(char)
                    i += 1
                elif is_punctuation(char):
                    # Leave punctuation marks as is
                    transformed.append(char)
                    i += 1
                else:
                    # Non-whitespace character, non-punctuation mark
                    transformed.append(char)
                    transformed.append(r'[\u0300-\u036F]*(<[^>]*>)*')
                    i += 1
            
            return ''.join(transformed)
        
        # 1. Handling $: patterns outside quotes
        def replace_dollar_colon_outside_quotes(match):
            """Handles $: unquoted patterns."""
            nonlocal flag_rp
            flag_rp = True
            
            content = match.group(1)  # text after $: before space
            transformed = transform_pattern_content(content)
            return f'"re:{transformed}"'
        
        # Looking for $: outside the quotes (until the next space)
        pattern_outside_quotes = r'\$:([^\s"]+)(?=\s|$)'
        result = re.sub(pattern_outside_quotes, replace_dollar_colon_outside_quotes, result)
        
        # 2. Handling "$:pattern" inside quotes
        def replace_dollar_colon_in_quotes(match):
            """Handles $: patterns inside quotes."""
            nonlocal flag_rp
            flag_rp = True
            
            full_match = match.group(0)  # whole string with quotes
            content = match.group(1)     # text between $: and closing quote
            
            transformed = transform_pattern_content(content)
            return f'"re:{transformed}'
        
        # We are looking for "$:..." before the closing quote
        pattern_inside_quotes = r'\"\$:([^"]*)\"'
        result = re.sub(pattern_inside_quotes, replace_dollar_colon_in_quotes, result)
        
        # 3. Processing $(...) patterns
        def replace_dollar_parentheses(match):
            """Processes $(...) patterns."""
            nonlocal flag_rp
            flag_rp = True
            
            content = match.group(1)  # text inside $(...)
            transformed = transform_pattern_content(content)
            return transformed
        
        # We are looking for $(...) -the minimum match to the first )
        pattern_dollar_paren = r'\$\(([^)]+)\)'
        result = re.sub(pattern_dollar_paren, replace_dollar_parentheses, result)
        
        return result, flag_rp


    txt2, changed = transform_search_string(txt)
    if changed:        
        original_search(self, txt2)        
    else:
        original_search(self, txt)
        


    def _update_navigation_buttons(self, sah):
        """Updates the state of history navigation buttons."""
        if not hasattr(self.browser, '_btn_back') or not hasattr(self.browser, '_btn_forward'):
            return
        
        # Back button
        if len(sah) > 1 and self.browser._all_history_n < len(sah) - 1:
            self.browser._btn_back.setEnabled(True)
            tooltip = q("q_Back") + " [Alt+Left]  " + sah[self.browser._all_history_n+1]             
        else:
            self.browser._btn_back.setEnabled(False)
            tooltip = q("q_Back") + " [Alt+Left]"
        self.browser._btn_back.setToolTip(tooltip)     

        
        # Forward button
        if self.browser._all_history_n > 0:
            self.browser._btn_forward.setEnabled(True)
            tooltip = q("q_Forward") + " [Alt+Right]  " + sah[self.browser._all_history_n-1]
        else:
            self.browser._btn_forward.setEnabled(False)
            tooltip = q("q_Forward") + " [Alt+Right]"
        self.browser._btn_forward.setToolTip(tooltip)


    sah = self.browser.mw.pm.profile.get("searchlist_all_history", [])
    # Initialize the pointer if it does not exist
    if not hasattr(self.browser, '_all_history_n'):
        self.browser._all_history_n = -1        

    if getDoNotDisplayDeckCurrent():
        if txt == "deck:current" and self.browser._line_edit().text() == "":
            self.browser._line_edit().setText("")
    else:
        if txt == "deck:current" and self.browser._line_edit().text() == "":
            self.browser._line_edit().setText("deck:current")
    
    if hasattr(self.browser, '_go_back_or_go_forward') and self.browser._go_back_or_go_forward == True:
        pass # don't remember anything when moving
    else:
        pressSHF9 = False # Pressing Shift+F9 is processed in a special way
        if hasattr(self.browser, '_pressSHF9') and self.browser._pressSHF9 == True:
            pressSHF9 = True

        separator = " cid:"         
        card_ids = self.browser.table.get_selected_card_ids() 
        str_card_ids = ""
        try:  
            if card_ids: 
                str_card_ids = str(card_ids[0]) 
        except:
            str_card_ids = ""

        rq = ""
        cid = ""
        # if the index is correct
        if self.browser._all_history_n >= 0 and self.browser._all_history_n < len(sah):
            try:
                # we get the request itself and cid
                cr_txt = sah[self.browser._all_history_n]            
                index_sep = cr_txt.rfind(separator)
                rq = cr_txt[:index_sep]
                cid = cr_txt[index_sep + len(separator):]   
            except:
                pass
                    
        # if you pressed Shift+F9 and the request has not changed, then we will update only the card_ids
        if pressSHF9 and rq.strip() != "" and rq.strip() == txt.strip() and str_card_ids != "":
            # replace it with it
            sah[self.browser._all_history_n] = rq + separator + str_card_ids    
        else:
            self.browser._all_history_n = 0 # list pointer to 1 element            
            txt += separator + str_card_ids
            # Check if the current search is already the first in history
            if not sah or (sah and sah[0] != txt):            
                # Add to the beginning of the list
                sah.insert(0, txt)        
                # Limiting the history size
                if len(sah) > 100:
                    sah = sah[:100]  # We leave only the last 100 requests

    self.browser._pressSHF9 = False

    # Update the state of the buttons
    _update_navigation_buttons(self, sah)
    
    self.browser.mw.pm.profile["searchlist_all_history"] = sah 

Table.search = patched_search



original__save_selection = Table._save_selection
def patched__save_selection(self) -> None:
    original__save_selection(self)   

    try:
        if self.is_notes_mode():
            if not hasattr(self, '_self_notes_mode'):                
                self._self_notes_mode = type('SaveObject', (), {})()
            sonm = self._self_notes_mode
        else:
            if not hasattr(self, '_self_cards_mode'):                
                self._self_cards_mode = type('SaveObject', (), {})()
            sonm = self._self_cards_mode 

        try:
            sonm._save_top_row = self._current().row()
        except:
            sonm._save_top_row = None 
        sonm._save_current_column = self._current().column() 
        sonm._save_current_columnVI = self._horizontal_header().visualIndex(sonm._save_current_column)    
        hsbar = self._view.horizontalScrollBar()
        if hsbar is not None:
            sonm._save_horizontalScrollBar_val = hsbar.value() 
            sonm._save_horizontalScrollBar_max = hsbar.maximum()
    except:
        pass
Table._save_selection = patched__save_selection  
        

original__restore_selection = Table._restore_selection
def patched__restore_selection(self, new_selected_and_current: Callable) -> None:
    original__restore_selection(self, new_selected_and_current)  
    
    try:
        if self.is_notes_mode():
            if not hasattr(self, '_self_notes_mode'):                
                self._self_notes_mode = type('SaveObject', (), {})()
            sonm = self._self_notes_mode
        else:
            if not hasattr(self, '_self_cards_mode'):                
                self._self_cards_mode = type('SaveObject', (), {})()
            sonm = self._self_cards_mode 
        
        try:
            sonm._save_top_row = self._current().row()
        except:
            sonm._save_top_row = None 

        if hasattr(sonm, '_save_top_row') and sonm._save_top_row is not None:                                               
            self._set_current(sonm._save_top_row, sonm._save_current_columnVI)            
            hsbar = self._view.horizontalScrollBar()
            if hsbar is not None:
                hsbar.setMaximum(sonm._save_horizontalScrollBar_max)
                hsbar.setValue(sonm._save_horizontalScrollBar_val)
            # self._scroll_to_column(sonm._save_current_columnVI) there's no need for that
               
    except:
        pass
Table._restore_selection = patched__restore_selection
    


from aqt.utils import (
    KeyboardModifiersPressed,
    askUser,
    getOnlyText,
    showInfo,
    showWarning,
    tooltip,
    tr,
)
from anki.collection import (
    Config,
    OpChanges,
    OpChangesWithCount,
    SearchJoiner,
    SearchNode,
)

from aqt.browser.sidebar.tree import SidebarTreeView 


from aqt.browser.sidebar.item import SidebarItem
from aqt.qt import QMenu, QModelIndex, QMessageBox
from aqt.deckbrowser import DeckBrowser
from anki.decks import DeckCollapseScope, DeckId, DeckTreeNode

from aqt.operations.deck import (
    add_deck_dialog,
    remove_decks,
    rename_deck,
    reparent_decks,
    set_current_deck,
    set_deck_collapsed,
)
from anki.decks import DeckCollapseScope, DeckId, DeckTreeNode




# NOT CRITICAL. PERHAPS SOMEDAY MAKE IT AN OPTION FOR THOSE WHO OFTEN DELETE BY ACCIDENT
# original__delete = DeckBrowser._delete

# def patched__delete(self, did: DeckId) -> None:
#     # ask, then delete
#     msg = QMessageBox(self.mw)
#     msg.setWindowTitle(tr.actions_delete())
#     msg.setIcon(QMessageBox_Warning)
#     msg.setText(f"{tr.decks_delete_deck()}'?")    
#     msg.setStandardButtons(QMessageBox_Cancel | QMessageBox_Ok)
#     msg.setDefaultButton(QMessageBox_Cancel)
#     if msg.exec() == QMessageBox_Ok:
#         original__delete(self, did)

# DeckBrowser._delete = patched__delete 


# original_delete_decks = SidebarTreeView.delete_decks

# def patched_delete_decks(self, _item: SidebarItem) -> None:
#     # ask, then delete
#     msg = QMessageBox(self.mw)
#     msg.setWindowTitle(tr.actions_delete())
#     msg.setIcon(QMessageBox_Warning)
#     msg.setText(f"{tr.decks_delete_deck()}'?")    
#     msg.setStandardButtons(QMessageBox_Cancel | QMessageBox_Ok)
#     msg.setDefaultButton(QMessageBox_Cancel)
#     if msg.exec() == QMessageBox_Ok:
#         original_delete_decks(self, _item)

# SidebarTreeView.delete_decks = patched_delete_decks



original__maybe_add_add_action = SidebarTreeView._maybe_add_add_action

def deck_create(selfdb : DeckBrowser, item: SidebarItem):
    # did = DeckId(item.id)    
    if op := add_deck_dialog(
            parent=selfdb.mw, default_text = item.name_prefix + item.name + "::" + selfdb.mw.col.decks.current()["name"]
        ):
            op.run_in_background()        

def patched__maybe_add_add_action(self, menu: QMenu, item: SidebarItem) -> None:
    if item.item_type.can_be_added_to():
        menu.addAction(tr.browsing_add_notes(), lambda: self._on_add(item))
        menu.addAction(tr.decks_create_deck(), lambda: deck_create(mw.deckBrowser, item) ) # lambda: mw.deckBrowser._on_create())        

SidebarTreeView._maybe_add_add_action = patched__maybe_add_add_action


original_update_search = SidebarTreeView.update_search

def patched_update_search(
        self,
        *terms: str | SearchNode,
        joiner: SearchJoiner = "AND",
    ) -> None:
    """Modify the current search string based on modifier keys, then refresh.
    The algorithm has been changed so that simply pressing Ctrl and then Shift again will not create the same query a second time,
    because he will consider this a desire to correct it.
    Ctrl+Shift replaces taking into account the inversion sign -
    Ctrl+Win or Shift+Win will erase when clicking on the same item as before.
    """
    mods = KeyboardModifiersPressed()
        
    # Get current search string
    current_search_text = self.browser.current_search().rstrip()    
    operators = ["AND", "OR"]
    for operator in operators:
        # Remove " operator" pattern (space before operator)
        if current_search_text.endswith(f" {operator}"):
            current_search_text = current_search_text[:-len(operator)-1].rstrip()

    # current_search_text = strip_outer_parentheses(current_search_text) 
    previous = SearchNode(parsable_text=current_search_text)
    current = self.mw.col.group_searches(*terms, joiner=joiner)
    
    # Convert current search node to text for comparison
    current_text = self.col.build_search_string(current).strip()

    if not(mods.control and mods.shift):    
        trimmed_text = ""
        # Check if current search ends with the new search term   
        if current_search_text.strip().endswith(current_text):
            # Remove the current_text from the end of previous search
            trimmed_text = current_search_text.rstrip()
            
            # Remove the current search term from the end
            if trimmed_text.endswith(current_text):
                trimmed_text = trimmed_text[:-len(current_text)].rstrip()

                # Remove trailing minus (negation operator)
                if trimmed_text.endswith("-"):
                    trimmed_text = trimmed_text[:-1].rstrip()
                
                # Remove trailing AND/OR operators and whitespace
                # Handle different possible endings
                operators = ["AND", "OR"]
                for operator in operators:
                    # Remove " operator" pattern (space before operator)
                    if trimmed_text.endswith(f" {operator}"):
                        trimmed_text = trimmed_text[:-len(operator)-1].rstrip()                                    
                
                if trimmed_text:
                    try:
                        previous = SearchNode(parsable_text=trimmed_text)
                    except:
                        previous = None
                else:
                    previous = None

    # if Alt pressed, invert
    if mods.alt and not(mods.control and mods.shift): # error correction when does not replace with Alt
        current = SearchNode(negated=current)

    try:        
        if mods.meta and (mods.control or mods.shift):
            if trimmed_text:
                search = trimmed_text
            else:
                search = current_search_text
        else:
            if previous is None:
                search = self.col.build_search_string(current)    
            else:
                if mods.control and mods.shift:
                    # If Ctrl+Shift, replace searches nodes of the same type.
                    # Use the potentially modified previous node
                    search = self.col.replace_in_search_node(previous, current)                
                    # error correction when does not replace with Alt
                    search = search.replace("-"+current_text, current_text)  
                    if mods.alt:                                       
                        search = search.replace(current_text, "-"+current_text)
                elif mods.control:
                    # If Ctrl, AND with previous
                    search = self.col.join_searches(previous, current, "AND")
                elif mods.shift:
                    # If Shift, OR with previous
                    search = self.col.join_searches(previous, current, "OR")
                else:
                    search = self.col.build_search_string(current)
    except Exception as e:
        showWarning(str(e))
    else:
        self.browser.search_for(search)


SidebarTreeView.update_search = patched_update_search             


 
def setup_double_click_handler(self):
    """Setting up a double click handler."""
    if not hasattr(self, 'table') or not hasattr(self.table, '_view'):
        return
    
    view = self.table._view
    
    def on_double_click(index):
        if not index.isValid():
            return
        
        # print(f"Double click in browser: [{index.row()}, {index.column()}]")
        
        def get_column_name_from_index(browser: Browser, column_index: int) -> str | None:
            """
           Gets the name of a column by its index in the browser table.            
            Args:
                browser: Anki browser object
                column_index: Index of a column in the table                
            Returns:
                Column name (for example 'Front', 'Back') or None
            """
            if not hasattr(browser, 'table') or not hasattr(browser.table, '_model'):
                return None            
            model = browser.table._model            
            #Getting a column by index
            try:
                column = model.column_at_section(column_index)
                if column:
                    return column.key
            except (IndexError, AttributeError):
                pass            
            return None
        

        def get_field_index_from_column_name(browser: Browser, column_name: str) -> int | None:
            """
            Gets the editor field index by column name.            
            Args:
                browser: Anki browser object
                column_name: Column name (eg 'Front', 'Back')                
            Returns:
                Field index in editor or None
            """
            if not browser.editor or not browser.editor.note:
                return None
            
            note = browser.editor.note
            model = note.model()
            
            if not model or 'flds' not in model:
                return None
            
            # We go through the fields and look for the corresponding
            fields = model['flds']
            for field_index, field in enumerate(fields):
                field_name = field.get('name', '')
                # Comparing field names (taking into account possible differences in formatting)
                if field_name.strip().lower() == column_name.strip().lower():
                    return field_index
            
            #trying to find additional fields "_field_"
            fields = model['flds']
            for field_index, field in enumerate(fields):
                field_name = field.get('name', '')
                # Comparing field names (taking into account possible differences in formatting)
                if "_field_"+field_name.strip().lower() == column_name.strip().lower():
                    return field_index


            # If there is no exact match, we try to find by partial match
            column_name_lower = column_name.strip().lower()
            for field_index, field in enumerate(fields):
                field_name = field.get('name', '').strip().lower()
                if column_name_lower in field_name or field_name in column_name_lower:
                    return field_index
            
            return None

        column_name = get_column_name_from_index(self, index.column())

        # print("column_name=", column_name)

        # We get the index of the corresponding field
        field_index = get_field_index_from_column_name(self, column_name)
        
        if field_index is not None:
            # Activate the editor with the selected field
            self.editor.web.setFocus()
            # Using a timer to ensure that focus is set after the editor opens
            QTimer.singleShot(50, lambda: self.editor.loadNote(focusTo=field_index))
        else:
            # # If the field is not found, activate the editor with the first field
            # self.editor.web.setFocus()
            # self.editor.loadNote(focusTo=0)
            pass        
    
    view.doubleClicked.connect(on_double_click)
        


Browser.setup_double_click_handler = setup_double_click_handler


# ========== ⬇⬇⬇⬇⬇ show note counts ⬇⬇⬇⬇⬇ ==========
from aqt import gui_hooks
from aqt.browser.sidebar.item import SidebarItemType

class SidebarCounterDelegate(QStyledItemDelegate):
    def __init__(self, parent=None, browser=None):
        super().__init__(parent)
        self.tree_view = parent
        self.browser = browser
        self.cache = {}
        
        # Figure space - space as wide as a number (U+2007)
        self.figure_space = "\u2007"
        
    def get_card_count(self, item):
        if item.item_type in (
            SidebarItemType.ROOT, SidebarItemType.SAVED_SEARCH_ROOT,
            SidebarItemType.TODAY_ROOT, SidebarItemType.FLAG_ROOT,
            SidebarItemType.CARD_STATE_ROOT, SidebarItemType.DECK_ROOT,
            SidebarItemType.NOTETYPE_ROOT, SidebarItemType.TAG_ROOT
        ):
            return None
            
        if not item.search_node:
            return None
            
        item_id = id(item)
        if item_id in self.cache:
            return self.cache[item_id]
            
        try:
            search_string = self.browser.mw.col.build_search_string(item.search_node)
            count = len(self.browser.mw.col.find_cards(search_string))
            self.cache[item_id] = count
            return count
        except:
            return None
    
    def format_with_fixed_width(self, count):
        """Format number with figure spaces for alignment"""
        if count is None:
            # 5 figure spaces + hash + space
            return f"{self.figure_space * 5}# "
        
        # Convert to string with leading zeros
        num_str = f"{count:05d}"
        # Replace zeros with figure spaces (except last digit? No, keep zeros as digits)
        # Actually we want digits for numbers, figure spaces only for alignment before #
        return f"{num_str}# "
    
    def paint(self, painter, option, index):
        item = self.tree_view.model().item_for_index(index)
        if not item:
            super().paint(painter, option, index)
            return
        
        count = self.get_card_count(item)
        original_name = item.name        
        
        if count is not None:
            if getShowNoteCounts():
                # Format with a fixed width
                if count == 0:
                    # For zero: 5 figure spaces + "# "
                    # prefix = f"{self.figure_space * 5}# "
                    prefix = f"{self.figure_space * 4}0# "
                else:
                    # For numbers: the number itself + ". "
                    # Adding figure spaces to the desired width
                    num_str = str(count)
                    spaces_needed = 5 - len(num_str)
                    prefix = f"{self.figure_space * spaces_needed}{num_str}# "
                
                item.name = f"{prefix}{original_name}"
            else:
                item.name = original_name
        else:
            item.name = original_name
        
        super().paint(painter, option, index)
        item.name = original_name


class SidebarCounter:
    def __init__(self):
        # print("Sidebar Counter: Loading...")
        gui_hooks.browser_will_show.append(self.on_browser_show)
        gui_hooks.browser_did_search.append(self.on_browser_search)
        self.delegate = None
        
    def on_browser_show(self, browser):
        QTimer.singleShot(500, lambda: self.setup_delegate(browser))
        
    def on_browser_search(self, browser, search_text=None):
        if self.delegate:
            self.delegate.cache.clear()
            if hasattr(browser, 'sidebar'):
                browser.sidebar.update()
        
    def setup_delegate(self, browser):
        if not hasattr(browser, 'sidebar'):
            QTimer.singleShot(500, lambda: self.setup_delegate(browser))
            return
            
        tree_view = browser.sidebar
        self.delegate = SidebarCounterDelegate(tree_view, browser)
        tree_view.setItemDelegate(self.delegate)        

counter = SidebarCounter()

# ========== ⬆⬆⬆⬆⬆ show note counts ⬆⬆⬆⬆⬆ ==========


# ========== ⬇⬇⬇⬇⬇ Current line number ⬇⬇⬇⬇⬇ ==========
original_update_title = Browser.updateTitle

def patched_update_title(self):
    """Enhanced updateTitle with row number"""    
    original_update_title(self)
    
    if hasattr(self, 'table'):
        cur = self.table.len()
        if cur > 0:
            current_index = self.table._current() # OR self.table._selection_model().currentIndex()
            row_number = 1
            if current_index.isValid():
                row_number = current_index.row() + 1
            
            current_title = self.windowTitle()            
            if ', n=' in current_title:
                current_title = current_title.split(', n=')[0]
            row_pr = round((row_number / cur) * 100)
            self.setWindowTitle(f"{current_title}, n={row_number} ({row_pr}%)")

        else:
            current_title = self.windowTitle()
            if ', n=' in current_title:
                current_title = current_title.split(', n=')[0]
            

Browser.updateTitle = patched_update_title

# ========== ⬆⬆⬆⬆⬆ Current line number ⬆⬆⬆⬆⬆ ==========




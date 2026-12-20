# SPDX-License-Identifier: AGPL-3.0-or-later
# Partial stub of frappe/website/doctype/web_page/web_page.py (frappe v16.62.2, MIT): only the names the in-house apps use, with the source's own annotations.
from frappe.types import DF
from frappe.website.doctype.web_page_block.web_page_block import WebPageBlock
from frappe.website.website_generator import WebsiteGenerator
class WebPage(WebsiteGenerator):
	breadcrumbs: DF.Code | None
	content_type: DF.Literal['Rich Text', 'Markdown', 'HTML', 'Page Builder', 'Slideshow']
	context_script: DF.Code | None
	css: DF.Code | None
	dynamic_route: DF.Check
	dynamic_template: DF.Check
	enable_comments: DF.Check
	end_date: DF.Datetime | None
	full_width: DF.Check
	header: DF.HTMLEditor | None
	idx: DF.Int
	insert_style: DF.Check
	javascript: DF.Code | None
	main_section: DF.TextEditor | None
	main_section_html: DF.HTMLEditor | None
	main_section_md: DF.MarkdownEditor | None
	meta_description: DF.SmallText | None
	meta_image: DF.AttachImage | None
	meta_title: DF.Data | None
	module: DF.Link | None
	page_blocks: DF.Table[WebPageBlock]
	published: DF.Check
	route: DF.Data | None
	show_sidebar: DF.Check
	show_title: DF.Check
	slideshow: DF.Link | None
	start_date: DF.Datetime | None
	text_align: DF.Literal['Left', 'Center', 'Right']
	title: DF.Data
	website_sidebar: DF.Link | None
	def validate(self) -> None: ...

# Coordinator-verified control metadata (describe_control, this session)

## HtmlViewer  (creation keyword: `Control: HtmlViewer`, Classic family, no children)
Inputs: AutoHeight (Boolean, default false), BorderColor, BorderStyle (BorderStyle.None|Solid|Dashed|Dotted), BorderThickness, Color, ContentLanguage, DisabledBorderColor, DisabledFill, DisplayMode, Fill (default transparent), Font (Font.'Segoe UI' etc.), Height, HoverBorderColor, HtmlText, OnSelect, PaddingTop/Bottom/Left/Right (default 5 - set 0 for edge-to-edge HTML), Size, Tooltip, Visible, Width, X, Y.
In AutoLayout parent: AlignInContainer, FillPortions, LayoutMinWidth (default 200 - set 0), LayoutMinHeight (default 40), LayoutMaxWidth, LayoutMaxHeight.
NO AccessibleLabel, NO Radius*, NO TabIndex. Put radius/shadow in the HTML.

## ModernBadge  (creation keyword: `Control: ModernBadge`)
Inputs: AccessibleLabel, Align (Align.Center default), Appearance (BadgeAppearance.Filled|Ghost|Outline|Tint; default Tint), BasePaletteColor (Color), BorderColor, BorderStyle, BorderThickness, Color, Content (Text), Fill, Font, FontWeight (FontWeight.*), Height (default 32), Icon (Text, Fluent icon name), IconPosition (BadgeIconPosition.Before|After), Intent (BadgeIntent.Attention|Caution|Critical|Highlight|Informative|Neutral|Positive|Urgent; default Positive), Italic, OnSelect, Padding*, Radius*, Shape (BadgeShape.Circular|Rounded|Square), Size, Tooltip, VerticalAlign, Visible, Width (default 64), X, Y.
In AutoLayout parent: AlignInContainer, FillPortions, LayoutMinWidth (default 64), LayoutMinHeight (default 32), LayoutMax*.
Prefer Intent for semantic colour (Positive=green, Caution/Attention=amber, Critical/Urgent=red, Informative=blue, Neutral=grey, Highlight=brand).

## ModernAvatar  (creation keyword: `Control: ModernAvatar`)
Inputs: AccessibleLabel, Appearance (AvatarColor.Brand|Navy|RoyalBlue|... ), Badge (PresenceBadge.None|Available|Away|Busy|Offline|'Do not disturb'|'Out of office'|Blocked|Unknown; DEFAULT Available - set PresenceBadge.None), BasePaletteColor, BorderColor, BorderStyle, BorderThickness, Color, Fill, Font, FontWeight, Height (default 64), Image (default User().Image), Name (default User().FullName), OnSelect, Padding*, Radius*, Shape (AvatarShape.Circular|Rounded|Square), Size, Tooltip, Visible, Width (default 64), X, Y.
In AutoLayout parent: AlignInContainer, FillPortions, LayoutMinWidth (default 64 - set to the avatar size), LayoutMinHeight (default 64 - set to the avatar size), LayoutMax*.

## Notes
- Accessibility checker requires AccessibleLabel on ModernBadge/ModernAvatar and TabIndex>=0 on interactive galleries/Images. Do not use AccessibleLabel: ="" (checker flags it).
- Gallery template row Width must be `=<galleryName>.TemplateWidth` (never Parent.TemplateWidth).
- No CountRows over data sources; use CountIf on the cached collections.

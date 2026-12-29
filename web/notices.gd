extends SceneTree
func _initialize()->void:
	var f:=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE)
	f.store_line("Godot Engine 4.4.1")
	f.store_line(Engine.get_license_text())
	f.store_line("Godot third-party notices")
	for c:Dictionary in Engine.get_copyright_info():
		f.store_line(c.name)
		for part:Dictionary in c.parts:
			for notice:String in part.copyright:f.store_line(notice)
			f.store_line(part.license)
	var info:=Engine.get_license_info()
	for name in info:
		f.store_line(name)
		f.store_line(info[name])
	f.close()
	quit()

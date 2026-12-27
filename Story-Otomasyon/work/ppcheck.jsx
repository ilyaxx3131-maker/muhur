var msgfile = new File(File($.fileName).parent.fsName + '/pp-log.txt');msgfile.open('w');msgfile.writeln('Premiere ' + app.version + ' ' +typeof app.newProject);msgfile.close();

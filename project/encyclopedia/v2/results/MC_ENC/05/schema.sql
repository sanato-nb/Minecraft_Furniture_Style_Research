-- MC-ENC-05: independent Minecraft catalog, metadata only until approved batches.
-- E01 remains the synthesis/publication schema. Bulk rows below store measured facts once.
PRAGMA foreign_keys=ON;
CREATE TABLE mc_chapter(id TEXT PRIMARY KEY,title TEXT NOT NULL,ownership TEXT NOT NULL) STRICT;
CREATE TABLE mc_subtopic(chapter_id TEXT NOT NULL REFERENCES mc_chapter(id),ordinal INTEGER NOT NULL,title TEXT NOT NULL,PRIMARY KEY(chapter_id,ordinal)) STRICT;
CREATE TABLE mc_topic(id TEXT PRIMARY KEY,chapter_id TEXT NOT NULL REFERENCES mc_chapter(id),title TEXT NOT NULL) STRICT;
CREATE TABLE mc_alias(topic_id TEXT NOT NULL REFERENCES mc_topic(id),phrase TEXT NOT NULL,normalized TEXT NOT NULL,PRIMARY KEY(topic_id,normalized)) STRICT;
CREATE INDEX mc_alias_lookup ON mc_alias(normalized);
CREATE TABLE mc_batch(batch_id TEXT PRIMARY KEY,revision TEXT NOT NULL,approval_ref TEXT NOT NULL CHECK(length(trim(approval_ref))>0),manifest_blob TEXT NOT NULL CHECK(length(manifest_blob)=40),status TEXT NOT NULL CHECK(status IN('APPROVED','SEALED')),UNIQUE(batch_id,revision)) STRICT;
CREATE TABLE mc_source_file(id INTEGER PRIMARY KEY,repository TEXT NOT NULL,ref TEXT NOT NULL,path TEXT NOT NULL,blob TEXT NOT NULL CHECK(length(blob)=40),rights TEXT NOT NULL CHECK(rights IN('APPROVED_DERIVED','REFERENCE_ONLY','HOLD')),UNIQUE(repository,ref,path,blob)) STRICT;
CREATE TABLE mc_source_locator(id INTEGER PRIMARY KEY,source_id INTEGER NOT NULL REFERENCES mc_source_file(id),kind TEXT NOT NULL CHECK(kind IN('CSV_KEY','SQL_PK','JSON_ID','LINES','IMAGE','REPORT_SECTION')),locator TEXT NOT NULL CHECK(length(trim(locator))>0),UNIQUE(source_id,kind,locator)) STRICT;
CREATE TABLE mc_item(revision TEXT NOT NULL,item_id TEXT NOT NULL,batch_id TEXT NOT NULL,kind TEXT NOT NULL CHECK(kind IN('release','asset','registered-object','model','element','face','texture','frame','uv-region','state','rule','option','application','part','observation','comparison','exception','runtime')),release_key TEXT NOT NULL CHECK(length(trim(release_key))>0),natural_key TEXT NOT NULL CHECK(json_valid(natural_key) AND json_type(natural_key)='array'),payload TEXT NOT NULL CHECK(json_valid(payload) AND json_type(payload)='object'),status TEXT NOT NULL CHECK(status IN('SOURCE','CALCULATED','OBSERVED','INFERRED','UNKNOWN','NOT_APPLICABLE')),reason TEXT,CHECK(status NOT IN('UNKNOWN','NOT_APPLICABLE') OR length(trim(coalesce(reason,'')))>0),PRIMARY KEY(revision,item_id),UNIQUE(revision,kind,release_key,natural_key),FOREIGN KEY(batch_id,revision) REFERENCES mc_batch(batch_id,revision)) STRICT;
CREATE TRIGGER mc_item_approved BEFORE INSERT ON mc_item WHEN NOT EXISTS(SELECT 1 FROM mc_batch WHERE batch_id=NEW.batch_id AND revision=NEW.revision AND status='APPROVED') BEGIN SELECT RAISE(ABORT,'approved batch required'); END;
CREATE TABLE mc_item_evidence(revision TEXT NOT NULL,item_id TEXT NOT NULL,field_path TEXT NOT NULL,locator_id INTEGER NOT NULL REFERENCES mc_source_locator(id),PRIMARY KEY(revision,item_id,field_path,locator_id),FOREIGN KEY(revision,item_id) REFERENCES mc_item) STRICT;
CREATE TABLE mc_relation(revision TEXT NOT NULL,from_id TEXT NOT NULL,kind TEXT NOT NULL,to_id TEXT NOT NULL,PRIMARY KEY(revision,from_id,kind,to_id),FOREIGN KEY(revision,from_id) REFERENCES mc_item,FOREIGN KEY(revision,to_id) REFERENCES mc_item) STRICT;
CREATE TABLE mc_item_topic(revision TEXT NOT NULL,item_id TEXT NOT NULL,topic_id TEXT NOT NULL REFERENCES mc_topic(id),relation TEXT NOT NULL CHECK(relation IN('DIRECT','SUPPORT')),PRIMARY KEY(revision,item_id,topic_id,relation),FOREIGN KEY(revision,item_id) REFERENCES mc_item) STRICT;
CREATE INDEX mc_item_kind ON mc_item(revision,kind,release_key);
CREATE INDEX mc_item_topic_lookup ON mc_item_topic(topic_id,relation,revision,item_id);
CREATE INDEX mc_locator_lookup ON mc_source_locator(source_id,kind,locator);
CREATE INDEX mc_relation_reverse ON mc_relation(revision,to_id,kind);
-- Bulk publication is separate from E01's synthesis publication. Only sealed batches are visible.
CREATE VIEW mc_available_item AS SELECT i.* FROM mc_item i JOIN mc_batch b USING(batch_id,revision) WHERE b.status='SEALED';

-- A batch cannot be sealed without evidence for each stored item.
CREATE TRIGGER mc_batch_initial BEFORE INSERT ON mc_batch WHEN NEW.status<>'APPROVED' BEGIN SELECT RAISE(ABORT,'initial batch must be approved'); END;
CREATE TRIGGER mc_batch_seal BEFORE UPDATE ON mc_batch WHEN OLD.status<>'APPROVED' OR NEW.status<>'SEALED' OR NEW.batch_id<>OLD.batch_id OR NEW.revision<>OLD.revision OR NEW.approval_ref<>OLD.approval_ref OR NEW.manifest_blob<>OLD.manifest_blob OR NOT EXISTS(SELECT 1 FROM mc_item WHERE batch_id=OLD.batch_id) OR EXISTS(SELECT 1 FROM mc_item i WHERE i.batch_id=OLD.batch_id AND NOT EXISTS(SELECT 1 FROM mc_item_evidence e JOIN mc_source_locator l ON l.id=e.locator_id JOIN mc_source_file s ON s.id=l.source_id WHERE e.revision=i.revision AND e.item_id=i.item_id AND s.rights='APPROVED_DERIVED')) BEGIN SELECT RAISE(ABORT,'seal requires approved evidence and immutable identity'); END;
CREATE TRIGGER mc_batch_no_delete BEFORE DELETE ON mc_batch BEGIN SELECT RAISE(ABORT,'batch history immutable'); END;
CREATE TRIGGER mc_item_no_update BEFORE UPDATE ON mc_item BEGIN SELECT RAISE(ABORT,'item immutable'); END;
CREATE TRIGGER mc_item_no_delete BEFORE DELETE ON mc_item BEGIN SELECT RAISE(ABORT,'item immutable'); END;
CREATE TRIGGER mc_item_evidence_draft_only BEFORE INSERT ON mc_item_evidence WHEN NOT EXISTS(SELECT 1 FROM mc_item i JOIN mc_batch b USING(batch_id,revision) WHERE i.revision=NEW.revision AND i.item_id=NEW.item_id AND b.status='APPROVED') BEGIN SELECT RAISE(ABORT,'sealed item immutable'); END;
CREATE TRIGGER mc_item_evidence_no_update BEFORE UPDATE ON mc_item_evidence BEGIN SELECT RAISE(ABORT,'link immutable'); END;
CREATE TRIGGER mc_item_evidence_no_delete BEFORE DELETE ON mc_item_evidence BEGIN SELECT RAISE(ABORT,'link immutable'); END;
CREATE TRIGGER mc_item_topic_draft_only BEFORE INSERT ON mc_item_topic WHEN NOT EXISTS(SELECT 1 FROM mc_item i JOIN mc_batch b USING(batch_id,revision) WHERE i.revision=NEW.revision AND i.item_id=NEW.item_id AND b.status='APPROVED') BEGIN SELECT RAISE(ABORT,'sealed item immutable'); END;
CREATE TRIGGER mc_item_topic_no_update BEFORE UPDATE ON mc_item_topic BEGIN SELECT RAISE(ABORT,'link immutable'); END;
CREATE TRIGGER mc_item_topic_no_delete BEFORE DELETE ON mc_item_topic BEGIN SELECT RAISE(ABORT,'link immutable'); END;
CREATE TRIGGER mc_relation_draft_only BEFORE INSERT ON mc_relation WHEN NOT EXISTS(SELECT 1 FROM mc_item i JOIN mc_batch b USING(batch_id,revision) WHERE i.revision=NEW.revision AND i.item_id=NEW.from_id AND b.status='APPROVED') BEGIN SELECT RAISE(ABORT,'sealed item immutable'); END;
CREATE TRIGGER mc_relation_no_update BEFORE UPDATE ON mc_relation BEGIN SELECT RAISE(ABORT,'link immutable'); END;
CREATE TRIGGER mc_relation_no_delete BEFORE DELETE ON mc_relation BEGIN SELECT RAISE(ABORT,'link immutable'); END;
CREATE TRIGGER mc_source_file_no_update BEFORE UPDATE ON mc_source_file BEGIN SELECT RAISE(ABORT,'source identity immutable'); END;
CREATE TRIGGER mc_source_file_no_delete BEFORE DELETE ON mc_source_file BEGIN SELECT RAISE(ABORT,'source identity immutable'); END;
CREATE TRIGGER mc_source_locator_no_update BEFORE UPDATE ON mc_source_locator BEGIN SELECT RAISE(ABORT,'source identity immutable'); END;
CREATE TRIGGER mc_source_locator_no_delete BEFORE DELETE ON mc_source_locator BEGIN SELECT RAISE(ABORT,'source identity immutable'); END;

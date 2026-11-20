CREATE TABLE IF NOT EXISTS `concursos` (
	`id_concurso` INTEGER NOT NULL AUTO_INCREMENT,
	`codigo_procedimento` VARCHAR(20) NOT NULL UNIQUE,
	`titulo` VARCHAR(100) NOT NULL,
	`tipo_procedimento` ENUM('Concurso Público', 'Ajuste Direto', 'Concurso Restrito') NOT NULL,
	`data_publicacao` DATE NOT NULL,
	`created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	`updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	PRIMARY KEY(`id_concurso`)
);


CREATE TABLE IF NOT EXISTS `estado_concursos` (
	`id_estado` INTEGER NOT NULL AUTO_INCREMENT,
	`id_concurso` INTEGER NOT NULL,
	`tipo_estado` ENUM('Inicial', 'Ato Público', 'Análise de Propostas', 'Adjudicação') NOT NULL,
	`data_ato_publico` DATETIME NOT NULL,
	`created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	`updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	PRIMARY KEY(`id_estado`)
);


CREATE TABLE IF NOT EXISTS `anexos` (
	`id_anexo` INTEGER NOT NULL AUTO_INCREMENT,
	`id_concurso` INTEGER NOT NULL,
	`id_estado` INTEGER NOT NULL,
	`nome_anexo` VARCHAR(100) NOT NULL,
	`caminho_anexo` VARCHAR(255) NOT NULL,
	`created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	`updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
	PRIMARY KEY(`id_anexo`)
);


CREATE TABLE IF NOT EXISTS `usuarios` (
	`id` VARCHAR(255) NOT NULL,
	`email` VARCHAR(255) NOT NULL,
	`password` VARCHAR(255) NOT NULL,
	`role` ENUM('admin') NOT NULL,
	`created_at` TIMESTAMP NOT NULL,
	`updated_at` TIMESTAMP NOT NULL,
	PRIMARY KEY(`id`)
);


ALTER TABLE `estado_concursos`
ADD FOREIGN KEY(`id_concurso`) REFERENCES `concursos`(`id_concurso`)
ON UPDATE NO ACTION ON DELETE CASCADE;
ALTER TABLE `anexos`
ADD FOREIGN KEY(`id_concurso`) REFERENCES `concursos`(`id_concurso`)
ON UPDATE NO ACTION ON DELETE CASCADE;
ALTER TABLE `anexos`
ADD FOREIGN KEY(`id_estado`) REFERENCES `estado_concursos`(`id_estado`)
ON UPDATE NO ACTION ON DELETE SET NULL;
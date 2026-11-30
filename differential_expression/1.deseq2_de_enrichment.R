args <- commandArgs(trailingOnly=TRUE)

count_file <- args[1]
coldata_file <- args[2]
control_group <- args[3]
treatment_group <- args[4]
padj_cutoff <- as.numeric(args[5])
log2fc_cutoff <- as.numeric(args[6])
output_dir <- args[7]
gene2go_file <- args[8]
gene2ko_file <- args[9]
go2name_file <- args[10]
ko2name_file <- args[11]


dir.create(output_dir, showWarnings = FALSE)

suppressMessages(library(DESeq2))
suppressMessages(library(ggplot2))
suppressMessages(library(pheatmap))
suppressMessages(library(clusterProfiler))
suppressMessages(library(enrichplot))

############################
# 1. 读取数据
############################

counts <- read.delim(count_file, check.names=FALSE)
rownames(counts) <- counts[,1]
counts <- counts[,-1, drop=FALSE]

coldata <- read.delim(coldata_file, check.names=FALSE)
rownames(coldata) <- coldata[,1]
coldata <- coldata[,-1, drop=FALSE]

# 保证顺序一致
counts <- counts[, rownames(coldata)]
# Low expression filtering
keep <- rowSums(counts >= 10) >= 2
counts_raw <- counts
counts <- counts[keep,]
cat("Genes before filtering:", nrow(counts_raw), "\n")
cat("Genes after filtering:", nrow(counts), "\n")
# 设置分组
coldata$condition <- factor(coldata$condition)
coldata$condition <- relevel(coldata$condition, ref=control_group)

############################
# 2. 构建 DESeq2 对象
############################

dds <- DESeqDataSetFromMatrix(
  countData = counts,
  colData = coldata,
  design = ~ condition
)

dds <- DESeq(dds)

############################
# 3. 差异分析
############################

res <- results(dds, contrast=c("condition", treatment_group, control_group))
res <- res[order(res$padj), ]

res_df <- as.data.frame(res)
res_df$gene <- rownames(res_df)

# LFC shrink（推荐）
resLFC <- lfcShrink(dds, coef=2, type="apeglm")
resLFC_df <- as.data.frame(resLFC)
resLFC_df$gene <- rownames(resLFC_df)

# ================= DEG 筛选 =================
# 根据 padj_cutoff筛选 用于富集分析
res_df$padj[is.na(res_df$padj)] <- 1
res_filtered <- subset(res_df, padj < padj_cutoff & abs(log2FoldChange) > log2fc_cutoff)
up_genes <- subset(res_df, padj < padj_cutoff & log2FoldChange > log2fc_cutoff)
down_genes <- subset(res_df, padj < padj_cutoff & log2FoldChange < -log2fc_cutoff)

# 保存 DEG 基因列表
deg_all_genes  <- as.character(res_filtered$gene)
deg_up_genes   <- as.character(up_genes$gene)
deg_down_genes <- as.character(down_genes$gene)

cat("ALL genes:", length(deg_all_genes), "\n")
cat("UP genes:", length(deg_up_genes), "\n")
cat("DOWN genes:", length(deg_down_genes), "\n")

############################
# 4. 过滤
############################

res_filtered <- subset(res_df,
  padj < padj_cutoff &
  abs(log2FoldChange) > log2fc_cutoff
)

up_genes <- subset(res_df,
  padj < padj_cutoff &
  log2FoldChange > log2fc_cutoff
)

down_genes <- subset(res_df,
  padj < padj_cutoff &
  log2FoldChange < -log2fc_cutoff
)

############################
# 5. 统计汇总
############################

summary_info <- data.frame(
  total_genes = nrow(res_df),
  significant_genes = nrow(res_filtered),
  up_genes = nrow(up_genes),
  down_genes = nrow(down_genes)
)

############################
# 6. 归一化表达矩阵
############################

norm_counts <- counts(dds, normalized=TRUE)

############################
# 7. VST 变换
############################

vsd <- vst(dds, blind=FALSE)
vst_matrix <- assay(vsd)

############################
# 8. PCA 数据
############################

pcaData <- plotPCA(vsd, intgroup="condition", returnData=TRUE)
percentVar <- round(100 * attr(pcaData, "percentVar"))

pcaData$PC1_percent <- percentVar[1]
pcaData$PC2_percent <- percentVar[2]

############################
# PCA Plot
############################

png(file.path(output_dir, "PCA_plot.png"),
    width=900, height=800)

ggplot(pcaData,
       aes(x=PC1,
           y=PC2,
           color=condition)) +
  geom_point(size=4) +
  theme_minimal(base_size=14) +
  labs(
    title="PCA Plot",
    x=paste0("PC1: ", percentVar[1], "%"),
    y=paste0("PC2: ", percentVar[2], "%")
  )

dev.off()
############################
# 9. 样本相关性
############################

sample_cor <- cor(assay(vsd))

############################
# 10. Volcano 数据
############################

res_df$padj[is.na(res_df$padj)] <- 1

volcano_df <- data.frame(
  gene = rownames(res_df),
  log2FC = res_df$log2FoldChange,
  negLog10Padj = -log10(res_df$padj),
  padj = res_df$padj
)

volcano_df$negLog10Padj[is.infinite(volcano_df$negLog10Padj)] <- 0

# 标记显著性
volcano_df$threshold <- "NotSig"

volcano_df$threshold[
  volcano_df$padj < padj_cutoff &
  volcano_df$log2FC > log2fc_cutoff
] <- "Up"

volcano_df$threshold[
  volcano_df$padj < padj_cutoff &
  volcano_df$log2FC < -log2fc_cutoff
] <- "Down"
############################
# Volcano Plot
############################

png(file.path(output_dir, "Volcano_plot.png"),
    width=900, height=800)

ggplot(volcano_df,
       aes(x=log2FC,
           y=negLog10Padj,
           color=threshold)) +
  geom_point(size=1.2, alpha=0.7) +
  scale_color_manual(values=c(
    "Up"="red",
    "Down"="blue",
    "NotSig"="grey"
  )) +
  geom_vline(xintercept=c(-log2fc_cutoff, log2fc_cutoff),
             linetype="dashed") +
  geom_hline(yintercept=-log10(padj_cutoff),
             linetype="dashed") +
  theme_minimal(base_size = 14) +
  labs(title="Volcano Plot",
       x="Log2 Fold Change",
       y="-Log10 Adjusted P-value",
       color="Significance")

dev.off()

############################
# 11. MA 数据
############################

ma_df <- data.frame(
  baseMean = res_df$baseMean,
  log2FC = res_df$log2FoldChange,
  padj = res_df$padj
)
############################
# MA Plot
############################

png(file.path(output_dir, "MA_plot.png"),
    width=900, height=800)

plotMA(res, ylim=c(-5,5))

dev.off()
############################
# 12. Top 50 基因
############################

top50 <- head(res_df, 50)

############################
# Heatmap Top50
############################

select_genes <- rownames(top50)

png(file.path(output_dir, "Heatmap_top50.png"),
    width=900, height=1200)

pheatmap(
  vst_matrix[select_genes, ],
  scale="row",
  annotation_col=coldata,
  show_rownames=TRUE,
  fontsize_row=6
)

dev.off()
############################
# Sample Correlation Heatmap
############################

png(file.path(output_dir, "Sample_correlation_heatmap.png"),
    width=900, height=800)

pheatmap(sample_cor)

dev.off()
############################
# 13. 输出文件
############################

write.table(res_df,
  file=file.path(output_dir,"DEG_all_results.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

write.table(res_filtered,
  file=file.path(output_dir,"DEG_filtered.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

write.table(up_genes,
  file=file.path(output_dir,"DEG_up.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

write.table(down_genes,
  file=file.path(output_dir,"DEG_down.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

write.table(summary_info,
  file=file.path(output_dir,"summary.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

write.table(norm_counts,
  file=file.path(output_dir,"normalized_counts.txt"),
  sep="\t", quote=FALSE)

write.table(vst_matrix,
  file=file.path(output_dir,"vst_matrix.txt"),
  sep="\t", quote=FALSE)

# write.table(pcaData,
#   file=file.path(output_dir,"PCA_data.txt"),
#   sep="\t", quote=FALSE)

write.table(sample_cor,
  file=file.path(output_dir,"sample_correlation.txt"),
  sep="\t", quote=FALSE)

# write.table(volcano_df,
#   file=file.path(output_dir,"volcano_data.txt"),
#   sep="\t", quote=FALSE, row.names=FALSE)

write.table(ma_df,
  file=file.path(output_dir,"MA_data.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

write.table(top50,
  file=file.path(output_dir,"top50.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

write.table(resLFC_df,
  file=file.path(output_dir,"DEG_shrink_results.txt"),
  sep="\t", quote=FALSE, row.names=FALSE)

############################
# 14. GO / KEGG enrichment
############################
go2name <- read.table(
  go2name_file,
  sep="\t",
  header=FALSE,
  stringsAsFactors=FALSE,
  quote=""
)
colnames(go2name) <- c("GO","Description")

if (file.exists(gene2go_file)) {
  gene2go <- read.table(
    gene2go_file,
    sep="\t",
    header=FALSE,
    stringsAsFactors=FALSE
  )
  colnames(gene2go) <- c("gene","GO")
  gene2go <- gene2go[, c("GO","gene")]
  universe_gene <- intersect(rownames(counts), unique(gene2go$gene))
  cat("Background genes:", length(universe_gene), "\n")
  run_go <- function(gene_list, label){
    gene_list <- intersect(gene_list, gene2go$gene)
    cat("front genes:", length(gene_list), "\n")
    if(length(gene_list) < 5){
      return(NULL)
    }
    ego <- enricher(
      gene = gene_list,
      universe = universe_gene,
      TERM2GENE = gene2go,
      TERM2NAME = go2name,
      pvalueCutoff = 0.05,
      qvalueCutoff = 0.2,
      minGSSize = 10,
      maxGSSize = 500
    )
    if (!is.null(ego) && nrow(as.data.frame(ego)) > 0) {
      write.table(
        as.data.frame(ego),
        file=file.path(output_dir,
        paste0("GO_",label,"_enrichment.txt")),
        sep="\t",
        quote=FALSE,
        row.names=FALSE
      )
      png(file.path(output_dir,
          paste0("GO_",label,"_dotplot.png")),
          width=900,
          height=800)
      print(dotplot(ego, showCategory=20, label_format = 50) +
            ggtitle(paste("GO enrichment:",label)))
      dev.off()
      cat('112')
      png(file.path(output_dir,
           paste0("GO_",label,"_barplot.png")),
           width=900,
           height=800)
      print(barplot(ego, showCategory=20, label_format = 50) +
           ggtitle(paste("GO enrichment:",label)))
      dev.off()
      # GO cnetplot
      cat('113')
        png(file.path(output_dir,
            paste0("GO_",label,"_cnetplot.png")),
            width=1000,
            height=900)
        print(
          cnetplot(
            ego,
            showCategory = 10
          ) +
          ggtitle(paste("GO gene-concept network:", label))
        )
        dev.off()
    }
  }
  run_go(deg_all_genes,  "ALL")
  run_go(deg_up_genes,   "UP")
  run_go(deg_down_genes, "DOWN")
}

############################
# KEGG enrichment
############################
ko2name <- read.table(
  ko2name_file,
  sep="\t",
  header=FALSE,
  stringsAsFactors=FALSE,
  quote=""
)
colnames(ko2name) <- c("KO","Description")
if (file.exists(gene2ko_file)) {
  gene2ko <- read.table(
    gene2ko_file,
    sep="\t",
    header=FALSE,
    stringsAsFactors=FALSE
  )
  colnames(gene2ko) <- c("gene","KO")
  gene2ko <- gene2ko[, c("KO","gene")]
  universe_gene <- intersect(rownames(counts), unique(gene2ko$gene))
  run_kegg <- function(gene_list, label){
    gene_list <- intersect(gene_list, gene2ko$gene)
    if(length(gene_list) < 5){
      return(NULL)
    }
    ekegg <- enricher(
      gene = gene_list,
      universe = universe_gene,
      TERM2GENE = gene2ko,
      TERM2NAME = ko2name,
      pvalueCutoff = 0.05,
      qvalueCutoff = 0.2,
      minGSSize = 10,
      maxGSSize = 500
    )
    if (!is.null(ekegg) && nrow(as.data.frame(ekegg)) > 0) {
      write.table(
        as.data.frame(ekegg),
        file=file.path(output_dir,
        paste0("KEGG_",label,"_enrichment.txt")),
        sep="\t",
        quote=FALSE,
        row.names=FALSE
      )
      cat('11')
      png(file.path(output_dir,
          paste0("KEGG_",label,"_dotplot.png")),
          width=900,
          height=800)
      print(dotplot(ekegg, showCategory=20, label_format = 50) +
            ggtitle(paste("KEGG enrichment:",label)))
      dev.off()
      cat('12')
      png(file.path(output_dir,
        paste0("KEGG_",label,"_barplot.png")),
        width=900,
        height=800)
      print(barplot(ekegg, showCategory=20, label_format = 50) +
        ggtitle(paste("KEGG enrichment:",label)))
      dev.off()
      # KEGG gene-pathway network
      cat('13')
        png(file.path(output_dir,
            paste0("KEGG_",label,"_cnetplot.png")),
            width=1000,
            height=900)
        print(
          cnetplot(
            ekegg,
            showCategory = 10
          ) +
          ggtitle(paste("KEGG gene-pathway network:", label))
        )
        dev.off()
    }
  }
  run_kegg(deg_all_genes,  "ALL")
  run_kegg(deg_up_genes,   "UP")
  run_kegg(deg_down_genes, "DOWN")
}
cat("DESeq2 analysis completed successfully.\n")

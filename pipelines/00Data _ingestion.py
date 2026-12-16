from pyspark import pipelines as dp

@dp.table
def diabetes_raw():
    return(
        spark.readStream
        .format("cloudFiles")
        .option('cloudFiles.format', 'csv')
        .option('header','true')
        .option('cloudFiles.inferColumnTypes','true')
        .load('/Volumes/workspace/default/diabetes_project/incoming_data')
    )
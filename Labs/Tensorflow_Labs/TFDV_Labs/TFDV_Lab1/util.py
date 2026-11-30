import pandas as pd
from tensorflow_metadata.proto.v0.statistics_pb2 import DatasetFeatureStatisticsList


def add_extra_rows(df):
    rows = [
        {
            'age': 46, 
            'fnlwgt': 257473, 
            'education': 'Bachelors', 
            'education-num': 8,
            'marital-status': 'Married-civ-spouse', 
            'occupation': 'Plumber', 
            'relationship': 'Husband', 
            'race': 'Other', 
            'sex': 'Male',
            'capital-gain': 1000, 
            'capital-loss': 0, 
            'hours-per-week': 41, 
            'native-country': 'Australia',
            'label': '>50K'
        },
        {
            'age': 0, 
            'workclass': 'Private', 
            'fnlwgt': 257473, 
            'education': 'Masters', 
            'education-num': 8,
            'marital-status': 'Married-civ-spouse', 
            'occupation': 'Adm-clerical', 
            'relationship': 'Wife', 
            'race': 'Asian', 
            'sex': 'Female',
            'capital-gain': 0, 
            'capital-loss': 0, 
            'hours-per-week': 40, 
            'native-country': 'Pakistan',
            'label': '>50K'
        },
        {
            'age': 1000, 
            'workclass': 'Private', 
            'fnlwgt': 257473, 
            'education': 'Masters', 
            'education-num': 8,
            'marital-status': 'Married-civ-spouse', 
            'occupation': 'Prof-specialty', 
            'relationship': 'Husband', 
            'race': 'Black', 
            'sex': 'Male',
            'capital-gain': 0, 
            'capital-loss': 0, 
            'hours-per-week': 20, 
            'native-country': 'Cameroon',
            'label': '<=50K'
        },
        {
            'age': 25, 
            'workclass': '?', 
            'fnlwgt': 257473, 
            'education': 'Masters', 
            'education-num': 8,
            'marital-status': 'Married-civ-spouse', 
            'occupation': 'gamer', 
            'relationship': 'Husband', 
            'race': 'Asian', 
            'sex': 'Female',
            'capital-gain': 0, 
            'capital-loss': 0, 
            'hours-per-week': 50, 
            'native-country': 'Mongolia',
            'label': '<=50K'
        }
    ]
    
    # DataFrame.append was removed in pandas 2.0, so use pd.concat instead
    df = pd.concat([df, pd.DataFrame(rows)], ignore_index=True)

    return df


def add_my_extra_rows(df):
    '''My own bad rows, each one breaking a different rule in the schema.'''
    rows = [
        {   # hours-per-week far above anything possible in a week of work
            'age': 35, 'workclass': 'Private', 'fnlwgt': 200000, 'education': 'HS-grad',
            'education-num': 9, 'marital-status': 'Never-married', 'occupation': 'Sales',
            'relationship': 'Not-in-family', 'race': 'White', 'sex': 'Male',
            'capital-gain': 0, 'capital-loss': 0, 'hours-per-week': 168,
            'native-country': 'United-States', 'label': '<=50K'
        },
        {   # negative capital-gain
            'age': 52, 'workclass': 'Self-emp-inc', 'fnlwgt': 150000, 'education': 'Doctorate',
            'education-num': 16, 'marital-status': 'Divorced', 'occupation': 'Exec-managerial',
            'relationship': 'Unmarried', 'race': 'White', 'sex': 'Female',
            'capital-gain': -5000, 'capital-loss': 0, 'hours-per-week': 50,
            'native-country': 'United-States', 'label': '>50K'
        },
        {   # a value for `sex` that the training data never had (typo)
            'age': 29, 'workclass': 'Private', 'fnlwgt': 180000, 'education': 'Bachelors',
            'education-num': 13, 'marital-status': 'Never-married', 'occupation': 'Tech-support',
            'relationship': 'Own-child', 'race': 'Black', 'sex': 'M',
            'capital-gain': 0, 'capital-loss': 0, 'hours-per-week': 40,
            'native-country': 'United-States', 'label': '<=50K'
        },
        {   # a label that is not one of the two income classes
            'age': 41, 'workclass': 'Local-gov', 'fnlwgt': 120000, 'education': 'Masters',
            'education-num': 14, 'marital-status': 'Married-civ-spouse', 'occupation': 'Prof-specialty',
            'relationship': 'Husband', 'race': 'White', 'sex': 'Male',
            'capital-gain': 0, 'capital-loss': 0, 'hours-per-week': 45,
            'native-country': 'United-States', 'label': 'unknown'
        },
    ]
    return pd.concat([df, pd.DataFrame(rows)], ignore_index=True)


def get_slice_stats(sliced_stats, slice_name):
    '''
    Return one slice as a DatasetFeatureStatisticsList (the type
    visualize_statistics expects), looked up by its name instead of
    its position, because the order of slices is not guaranteed.
    '''
    for dataset in sliced_stats.datasets:
        if dataset.name == slice_name:
            stats_list = DatasetFeatureStatisticsList()
            stats_list.datasets.extend([dataset])
            return stats_list
    names = [d.name for d in sliced_stats.datasets]
    raise ValueError(f"No slice named '{slice_name}'. Available: {names}")
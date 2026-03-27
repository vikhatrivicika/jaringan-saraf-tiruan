import os
import pandas as pd
import numpy as np
import mysql.connector
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, StratifiedShuffleSplit
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt
from keras.utils import to_categorical
from keras.models import Sequential
from keras.layers import Dense, Dropout, Input
import itertools
import datetime
import pickle

# Establishing database connection
db = mysql.connector.connect(
    host='127.0.0.1',
    user='root',
    password='',
    database='jaringan_saraf_tiruan'
)

def process_data():
    query_variabel = '''
        SELECT variabel_tmv, kategori_tmv, id_tmo
        FROM tbl_m_variabel
    '''
    
    cursor = db.cursor()
    cursor.execute(query_variabel)
    data_variabel = cursor.fetchall()
    cursor.close()
    
    df_variabel = pd.DataFrame(data_variabel, columns=['variabel_tmv', 'kategori_tmv', 'id_tmo'])
    print("Fetched data from tbl_m_variabel:")
    print(df_variabel.head())

    query_output = '''
        SELECT id_tmo, output_tmo
        FROM tbl_m_output
    '''
    
    cursor = db.cursor()
    cursor.execute(query_output)
    data_output = cursor.fetchall()
    cursor.close()
    
    df_output = pd.DataFrame(data_output, columns=['id_tmo', 'output_tmo'])
    print("\nFetched data from tbl_m_output:")
    print(df_output.head())

    df = pd.merge(df_variabel, df_output, on='id_tmo')
    print("\nMerged DataFrame:")
    print(df.head())

    category_mapping = {
        'rendah': [1, 2],
        'sedang': [3, 4],
        'tinggi': [5, 6]
    }

    grouped = df.groupby('output_tmo')
    new_data = []

    for pola_asuh, group in grouped:
        combinations = {}
        for _, row in group.iterrows():
            variabel = row['variabel_tmv']
            kategori = row['kategori_tmv']
            if variabel not in combinations:
                combinations[variabel] = category_mapping[kategori]
            else:
                combinations[variabel] += category_mapping[kategori]

        keys = list(combinations.keys())
        values = [combinations[key] for key in keys]
        combinations_list = list(itertools.product(*values))

        print(f"\nProcessing pola_asuh: {pola_asuh}")
        print(f"Keys: {keys}")
        print(f"Values: {values}")
        print(f"Number of combinations: {len(combinations_list)}")

        for combination in combinations_list:
            if len(combination) < len(keys):
                combination = list(combination) + [float('nan')] * (len(keys) - len(combination))
            new_data.append(list(combination) + [pola_asuh])

    if new_data:
        print(f"\nShape of new_data: {len(new_data)} rows, {len(new_data[0])} columns")
        print(f"First few rows of new_data: {new_data[:5]}")

    transformed_df = pd.DataFrame(new_data, columns=keys + ['pola_asuh'])
    print(f"\nTransformed DataFrame shape: {transformed_df.shape}")
    print(f"Transformed DataFrame columns: {transformed_df.columns}")

    transformed_df = transformed_df.reindex(sorted(transformed_df.columns), axis=1)

    return transformed_df

def save_model_scaler_encoder(model, scaler, encoder, model_name):
    os.makedirs('model', exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    model.save(f'model/{model_name}_{timestamp}.keras')

    with open(f'model/{model_name}_scaler_{timestamp}.pkl', 'wb') as f:
        pickle.dump(scaler, f)

    with open(f'model/{model_name}_encoder_{timestamp}.pkl', 'wb') as f:
        pickle.dump(encoder, f)

    cursor = db.cursor()
    insert_query = '''
        INSERT INTO tbl_m_model (nama_model_tmm, scaler_tmm, encoder_tmm)
        VALUES (%s, %s, %s)
    '''
    cursor.execute(insert_query, (f'{model_name}_{timestamp}.keras', f'{model_name}_scaler_{timestamp}.pkl', f'{model_name}_encoder_{timestamp}.pkl'))
    db.commit()
    cursor.close()

def plot_and_save_confusion_matrix(y_true, y_pred, filename):
    labels = np.unique(y_true)
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
    disp.plot(cmap=plt.cm.Blues)
    plt.title('Confusion Matrix')
    plt.savefig(filename)
    plt.close()

def plot_and_save_classification_report(y_true, y_pred, filename):
    labels = np.unique(y_true)
    report = classification_report(y_true, y_pred, labels=labels, output_dict=True)
    df_report = pd.DataFrame(report).transpose()
    df_report.to_csv(filename.replace('.png', '.csv'))  # Save the report as a CSV file
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.axis('tight')
    ax.axis('off')
    table = ax.table(cellText=df_report.values, colLabels=df_report.columns, rowLabels=df_report.index, cellLoc='center', loc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    plt.title('Classification Report')
    plt.savefig(filename)
    plt.close()

def plot_and_save_training_history(history, filename):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4))

    # Plot training & validation accuracy values
    axs[0].plot(history.history['accuracy'])
    axs[0].plot(history.history['val_accuracy'])
    axs[0].set_title('Model Accuracy')
    axs[0].set_ylabel('Accuracy')
    axs[0].set_xlabel('Epoch')
    axs[0].legend(['Train', 'Validation'], loc='upper left')

    # Plot training & validation loss values
    axs[1].plot(history.history['loss'])
    axs[1].plot(history.history['val_loss'])
    axs[1].set_title('Model Loss')
    axs[1].set_ylabel('Loss')
    axs[1].set_xlabel('Epoch')
    axs[1].legend(['Train', 'Validation'], loc='upper left')

    plt.savefig(filename)
    plt.close()

def build_and_train_model(df, model_name):
    X = df.drop(columns=['pola_asuh'])  
    y = df['pola_asuh']  

    encoder = LabelEncoder()
    encoded_y = encoder.fit_transform(y)
    y_dummy = to_categorical(encoded_y)  

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    sss = StratifiedShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_index, test_index = next(sss.split(X_scaled, encoded_y))
    X_train, X_test = X_scaled[train_index], X_scaled[test_index]
    y_train, y_test = y_dummy[train_index], y_dummy[test_index]
    y_train_encoded, y_test_encoded = encoded_y[train_index], encoded_y[test_index]

    sss_val = StratifiedShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_index, val_index = next(sss_val.split(X_train, y_train_encoded))
    X_train, X_val = X_train[train_index], X_train[val_index]
    y_train, y_val = y_train[train_index], y_train[val_index]
    y_train_encoded, y_val_encoded = y_train_encoded[train_index], y_train_encoded[val_index]

    y_train_labels = encoder.inverse_transform([np.argmax(y) for y in y_train])
    y_val_labels = encoder.inverse_transform([np.argmax(y) for y in y_val])

    train_data = pd.DataFrame(X_train, columns=df.drop(columns=['pola_asuh']).columns)
    train_data['pola_asuh'] = y_train_labels

    val_data = pd.DataFrame(X_val, columns=df.drop(columns=['pola_asuh']).columns)
    val_data['pola_asuh'] = y_val_labels

    train_csv_filename = 'train_data.csv'
    val_csv_filename = 'val_data.csv'

    train_data.to_csv(train_csv_filename, index=False)
    val_data.to_csv(val_csv_filename, index=False)

    print(f"Train data saved to {train_csv_filename}")
    print(f"Validation data saved to {val_csv_filename}")

    model = Sequential()
    model.add(Input(shape=(X_train.shape[1],)))
    model.add(Dense(12, activation='relu'))
    model.add(Dropout(0.2))  
    model.add(Dense(8, activation='relu'))
    model.add(Dropout(0.2))  
    model.add(Dense(y_dummy.shape[1], activation='softmax'))

    model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])

    history = model.fit(X_train, y_train, validation_data=(X_val, y_val), epochs=50, batch_size=10, verbose=1)

    scores = model.evaluate(X_test, y_test)
    print("\nAccuracy of Neural Network model on test data: %.2f%%" % (scores[1] * 100))

    save_model_scaler_encoder(model, scaler, encoder, model_name)

    y_test_pred = np.argmax(model.predict(X_test), axis=1)
    y_test_true = np.argmax(y_test, axis=1)
    labels = encoder.classes_[np.unique(y_test_true)]

    os.makedirs('model/Gambar', exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    cm_filename = f'model/Gambar/confusion_matrix_{timestamp}.png'
    cr_filename = f'model/Gambar/classification_report_{timestamp}.png'
    th_filename = f'model/Gambar/training_history_{timestamp}.png'

    plot_and_save_confusion_matrix(y_test_true, y_test_pred, cm_filename)
    plot_and_save_classification_report(y_test_true, y_test_pred, cr_filename)
    plot_and_save_training_history(history, th_filename)

    return model, scaler, encoder

final_ordered_df = process_data()
model_name = 'model_name_placeholder'  

trained_model, trained_scaler, trained_encoder = build_and_train_model(final_ordered_df, model_name)

db.close()

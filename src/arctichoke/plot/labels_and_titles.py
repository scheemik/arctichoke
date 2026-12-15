import datetime
import warnings
import xarray as xr

from arctichoke.dataset.get_variable import get_variable_name
from arctichoke.params import NS_BBOX, PC_BBOX, QW_BBOX, QE_BBOX
from arctichoke.verify.verify_path import verify_path

def make_title(
    dataset: (str, [str], xr.Dataset),
    add_source_id: bool = True,
    add_experiment_id: bool = True,
    add_variant_label: bool = True,
    add_region: bool = True,
    add_time_stamp: bool = True,
    **kwargs,
):
    """ Create a title for the dataset for use in plots.

        Assemble a title to be used in plots for this dataset based on the specified attributes.

        Parameters
        ----------
        dataset : `str`, list of `str`, `xarray.Dataset`
            The dataset for which to make a title.
        add_source_id : `bool`, optional
            Whether to add the source ID to the title.
            Default is `True`.
        add_experiment_id : `bool`, optional
            Whether to add the eperiment ID to the title.
            Default is `True`.
        add_variant_label : `bool`, optional
            Whether to add the variant label to the title.
            Default is `True`.
        add_region : `bool`, optional
            Whether to add the region, if applicable, to the title.
            Checks for specific usage of `sellonlatbox` in the `history` attribute of the dataset.
            If the specific usage is not found, no region is added to the title.
            Default is `True`.
        add_time_stamp : `bool`, optional
            Whether to add the time stamp to the title. 
            This is only done if the given dataset only has one time value. 
            Default is `True`.
        **kwargs
            Keyword arguments to handle extras that might have been passed by the function above this one.

        Returns
        -------
        dataset_title : `str`
            The title for the dataset.
        
        Examples
        --------
        >>> from arctichoke.plot.labes_and_titles import make_title
        >>> example_file = '/arctichoke_data/bergybits/data/CMIP6/HighResMIP/EC-Earth-Consortium/EC-Earth3P-HR/hist-1950/r1i1p2f1/SImon/siconc/gn/v20181212/siconc_SImon_EC-Earth3P-HR_hist-1950_r1i1p2f1_gn_200001-200012.nc'
        >>> make_title(example_file)
        'EC-Earth3P-HR hist-1950 r1i1p1f1 '
        >>> import xarray as xr
        >>> example_xr = xr.open_dataset(example_file).isel(time=6)
        >>> make_title(example_xr)
        'EC-Earth3P-HR hist-1950 r1i1p1f1 2000-07-16T12:00:00.000000000 '
    """
    # Verify input arguments
    if isinstance(dataset, str):
        # Wrap that string into a list
        dataset = [dataset]
    if isinstance(dataset, type([])):
        if len(dataset) < 1:
            raise ValueError(f"(make_title) `dataset` must have at least one item. Got: {dataset}")
        for datafile in dataset:
            if not isinstance(datafile, str):
                raise TypeError(f"(make_title) Each item in `dataset` list must be a string. Got: {type(datafile)}")
            # Verify this is a valid path
            datafile = verify_path(datafile)
            if not datafile.endswith('.nc'):
                raise TypeError(f"(make_title) `datafile` must be a `.nc` filepath. Got: {datafile}")
        # Load all the files at once
        dataset = xr.open_mfdataset(dataset, data_vars='all')
    elif not isinstance(dataset, (xr.Dataset)):
        raise TypeError(f"(make_title) `dataset` must be a string, `xr.Dataset`. Got type: {type(dataset)}")
    if not isinstance(add_source_id, bool):
        raise TypeError(f"(make_title) `add_source_id` must be a `bool`. Got type: {type(add_source_id)}")
    if not isinstance(add_experiment_id, bool):
        raise TypeError(f"(make_title) `add_experiment_id` must be a `bool`. Got type: {type(add_experiment_id)}")
    if not isinstance(add_variant_label, bool):
        raise TypeError(f"(make_title) `add_variant_label` must be a `bool`. Got type: {type(add_variant_label)}")
    if not isinstance(add_region, bool):
        raise TypeError(f"(make_title) `add_region` must be a `bool`. Got type: {type(add_region)}")
    if not isinstance(add_time_stamp, bool):
        raise TypeError(f"(make_title) `add_time_stamp` must be a `bool`. Got type: {type(add_time_stamp)}")

    # Get the dataset's attribute keys
    attr_keys = dataset.attrs.keys()

    # Start the title string
    dataset_title = ""

    # Add the source ID
    if add_source_id:
        if 'source_id' not in attr_keys:
            raise KeyError(f"(make_title) `dataset` has no `source_id` attribute. Available attributes: {attr_keys}")
        dataset_title = f"{dataset_title}{dataset.attrs['source_id']} "
    # Add the experiment ID
    if add_experiment_id:
        if 'experiment_id' not in attr_keys:
            raise KeyError(f"(make_title) `dataset` has no `experiment_id` attribute. Available attributes: {attr_keys}")
        dataset_title = f"{dataset_title}{dataset.attrs['experiment_id']} "
    # Add the variant label
    if add_variant_label:
        if 'variant_label' in attr_keys:
            variant_label_attr = 'variant_label'
        elif 'parent_variant_label' in attr_keys:
            variant_label_attr = 'parent_variant_label'
        else:
            raise KeyError(f"(make_title) `dataset` has no `variant_label` or `parent_variant_label` attribute. Available attributes: {attr_keys}")
        dataset_title = f"{dataset_title}{dataset.attrs[variant_label_attr]} "
    # Add region
    if add_region:
        if 'history' in attr_keys:
            if f"-sellonlatbox,{NS_BBOX[3]},{NS_BBOX[2]},{NS_BBOX[1]},{NS_BBOX[0]}" in dataset.attrs['history'] or f"-sellonlatbox,{NS_BBOX[3]+360},{NS_BBOX[2]+360},{NS_BBOX[1]},{NS_BBOX[0]}" in dataset.attrs['history']:
                region_label = 'Nares Strait '
            elif f"-sellonlatbox,{PC_BBOX[3]},{PC_BBOX[2]},{PC_BBOX[1]},{PC_BBOX[0]}" in dataset.attrs['history'] or f"-sellonlatbox,{PC_BBOX[3]+360},{PC_BBOX[2]+360},{PC_BBOX[1]},{PC_BBOX[0]}" in dataset.attrs['history']:
                region_label = 'Parry Channel '
            elif f"-sellonlatbox,{QW_BBOX[3]},{QW_BBOX[2]},{QW_BBOX[1]},{QW_BBOX[0]}" in dataset.attrs['history'] or f"-sellonlatbox,{QW_BBOX[3]+360},{QW_BBOX[2]+360},{QW_BBOX[1]},{QW_BBOX[0]}" in dataset.attrs['history']:
                region_label = 'QEI West '
            elif f"-sellonlatbox,{QE_BBOX[3]},{QE_BBOX[2]},{QE_BBOX[1]},{QE_BBOX[0]}" in dataset.attrs['history'] or f"-sellonlatbox,{QE_BBOX[3]+360},{QE_BBOX[2]+360},{QE_BBOX[1]},{QE_BBOX[0]}" in dataset.attrs['history']:
                region_label = 'QEI East '
            else:
                region_label = ''
            dataset_title = f"{dataset_title}{region_label}"
    # Add the time stamp
    if add_time_stamp:
        # Get the coordinate names
        coord_names = list(dataset.coords.keys())
        # Find the time coordinate
        if 'time' in coord_names:
            time_coord = 'time'
        elif 'year' in coord_names:
            time_coord = 'year'
        elif 'month' in coord_names:
            time_coord = 'month'
        else:
            time_coord = False
        # Check whether there is more than one time slice
        if time_coord:
            if dataset[time_coord].size == 1:
                # Get the value of the time stamp as a string
                if time_coord == 'time': # Assume time format 'YYYY-MM-DDTHH:mm:ss.ns'
                    try:
                        this_time_stamp = str(dataset[time_coord].values[0]).split('T')[0]
                    except:
                        this_time_stamp = str(dataset[time_coord].values).split('T')[0]
                elif time_coord == 'year': # Assume format 'YYYY'
                    try:
                        this_time_stamp = str(dataset[time_coord].values[0])
                    except:
                        this_time_stamp = str(dataset[time_coord].values)
                elif time_coord == 'month': # Assume an integer
                    try:
                        # The year (1900) and day (1) are dummy values here
                        this_time_stamp = datetime.date(1900, int(dataset[time_coord].values), 1).strftime('%B')
                    except:
                        this_time_stamp = 'Month'
                # Add the time stamp to the title
                dataset_title = f"{dataset_title}{this_time_stamp} "
        # Check whether the number of months was limited
        if 'select_months' in dataset.attrs.keys():
            selected_months = str(dataset.attrs['select_months'])
            if selected_months == '[6, 7, 8, 9, 10]':
                selected_months = 'Summer'
            dataset_title = f"{dataset_title}{selected_months} "
        # Check whether this was a trend or climatology
        if 'trend_start' in attr_keys and 'trend_end' in attr_keys:
            dataset_title = f"{dataset_title}({dataset.attrs['trend_start']}-{dataset.attrs['trend_end']}) "
        elif 'climatology_start' in attr_keys and 'climatology_end' in attr_keys:
            dataset_title = f"{dataset_title}({dataset.attrs['climatology_start']}-{dataset.attrs['climatology_end']}) "
    # Check whether a climatology variable was used
    if 'climatology_var' in attr_keys:
        if dataset.attrs['climatology_var'] == 'sipacked':
            clim_title_suffix = 'Fixed Packed Ice'
        elif dataset.attrs['climatology_var'] == 'sislow':
            clim_title_suffix = 'Fixed Slow Ice'
        dataset_title = f"{dataset_title}{clim_title_suffix} "

    return dataset_title

def make_label(
    dataset: (str, [str], xr.DataArray, xr.Dataset),
    var: str = None,
    add_name: bool = True,
    add_units: bool = True,
    shorten: bool = True,
    verbose: bool = False,
    **kwargs,
):
    """ Create a label for the specified variable in the given dataset for use in plots.

        Assemble a label to be used in plots on axes or colorbars for the specified variable in the given dataset based on the specified attributes.

        Parameters
        ----------
        dataset : `str`, list of `str`, `xarray.DataArray`, `xarray.Dataset`
            The dataset for which to make a label.
        var : `str`, `None`, optional
            The variable in `dataset` for which to make a label.
            This is required if `dataset` is an `xarray.Dataset`. 
            Default is `None`. 
        add_name : `bool`, optional
            Whether to add the variable name to the label.
            Default is `True`.
        add_units : `bool`, optional
            Whether to add the units to the label.
            Default is `True`.
        shorten : `bool`, optional
            Whether to shorten parts of the label for brevity.
            Default is `True`.
        verbose : `bool`, optional
            Whether to verbosely output information as the function executes.
            Default is `False`.
        **kwargs
            Keyword arguments to handle extras that might have been passed by the function above this one.

        Returns
        -------
        dataset_label : `str`
            The label for the dataset.
        
        Examples
        --------
        >>> from arctichoke.plot.labes_and_titles import make_label
        >>> example_file = '/arctichoke_data/bergybits/data/CMIP6/HighResMIP/EC-Earth-Consortium/EC-Earth3P-HR/hist-1950/r1i1p2f1/SImon/siconc/gn/v20181212/siconc_SImon_EC-Earth3P-HR_hist-1950_r1i1p2f1_gn_200001-200012.nc'
        >>> make_label(example_file, 'siconc')
        'Sea Ice Area Fraction (Ocean Grid) (%) '
    """
    # Verify input arguments
    if isinstance(dataset, str):
        # Wrap that string into a list
        dataset = [dataset]
    if isinstance(dataset, type([])):
        if len(dataset) < 1:
            raise ValueError(f"(make_label) `dataset` must have at least one item. Got: {dataset}")
        for datafile in dataset:
            if not isinstance(datafile, str):
                raise TypeError(f"(make_label) Each item in `dataset` list must be a string. Got: {type(datafile)}")
            # Verify this is a valid path
            datafile = verify_path(datafile)
            if not datafile.endswith('.nc'):
                raise TypeError(f"(make_label) `datafile` must be a `.nc` filepath. Got: {datafile}")
        # Load all the files at once
        dataset = xr.open_mfdataset(dataset, data_vars='all')
    elif not isinstance(dataset, (xr.Dataset, xr.DataArray)):
        raise TypeError(f"(make_label) `dataset` must be a string, `xr.Dataset`, or `xarray.DataArray`. Got type: {type(dataset)}")
    if isinstance(var, type(None)):
        if isinstance(dataset, xr.Dataset):
            raise TypeError(f"(make_label) `var` must be a string if `dataset` is `xarray.Dataset`. Got type: {type(var)}")
    if not isinstance(var, (str, type(None))):
        raise TypeError(f"(make_label) `var` must be a string or `None`. Got type: {type(var)}")
    if not isinstance(add_name, bool):
        raise TypeError(f"(make_label) `add_name` must be a `bool`. Got type: {type(add_name)}")
    if not isinstance(add_units, bool):
        raise TypeError(f"(make_label) `add_units` must be a `bool`. Got type: {type(add_units)}")
    if not isinstance(shorten, bool):
        raise TypeError(f"(make_label) `shorten` must be a `bool`. Got type: {type(shorten)}")
    if not isinstance(verbose, bool):
        raise TypeError(f"(make_label) `verbose` must be a `bool`. Got type: {type(verbose)}")

    # Verify `dataset` has the specified variable
    if isinstance(dataset, xr.Dataset):
        actual_vars = get_variable_name(dataset)
        if var not in actual_vars:
            raise ValueError(f"(make_label) `dataset` must have the specified `var` {var}. Available variables: {actual_vars}")
        # Get this variable's attributes
        var_attrs = dataset[var].attrs
        # Get this variable's attribute keys
        attr_keys = dataset[var].attrs.keys()
    else:
        # Get this data array's attributes
        var_attrs = dataset.attrs
        # Get the data array's attribute keys
        attr_keys = dataset.attrs.keys()

    # Start the label string
    dataset_label = ""

    # Add the variable name
    if add_name:
        if 'long_name' in attr_keys:
            dataset_label = f"{dataset_label}{var_attrs['long_name']} "
        elif 'original_name' in attr_keys:
            dataset_label = f"{dataset_label}{var_attrs['original_name']} "
        elif 'standard_name' in attr_keys:
            dataset_label = f"{dataset_label}{var_attrs['standard_name']} "
        else:
            if isinstance(dataset, xr.Dataset):
                warnings.warn(f"(make_label) `dataset` has no `long_name`, `original_name`, or `standard_name` attribute. Using variable name: {var}", UserWarning)
                var_name = var
            else:
                warnings.warn(f"(make_label) `dataset` has no `long_name`, `original_name`, or `standard_name` attribute. Using xr.DataArray name: {dataset.name}", UserWarning)
                var_name = dataset.name
            dataset_label = f"{dataset_label}{var_name} "
    # Add the units
    if add_units:
        if 'units' in attr_keys:
            dataset_label = f"{dataset_label}({var_attrs['units']}) "
        else:
            warnings.warn(f"(make_label) `dataset` has no `units` attribute. Skipping units in label.", UserWarning)
    # Shorten the label, if applicable
    if shorten:
        for phrase in [' (Ocean Grid)', ' (1: Yes, 0: No)', ' Masked']:
            if phrase in dataset_label:
                # Remove the phrase from the label by replacing it with a blank string
                dataset_label = dataset_label.replace(phrase, '')
                if verbose:
                    print(f"(make_label) Removing phrase {phrase} from label: {dataset_label}")
        if 'Area Fraction' in dataset_label:
            # Shorten this part of the label which indicates Sea Ice Concentration
            dataset_label = dataset_label.replace('Area Fraction', 'Conc.')
            if verbose:
                print(f"(make_label) Replaced phrase 'Area Fraction' in label with 'Conc.'")
        if 'Recalculated' in dataset_label:
            # Shorten this part of the label which indicates Recalculated Sea Ice Concentration
            dataset_label = dataset_label.replace('Recalculated', 'RC')
            if verbose:
                print(f"(make_label) Replaced phrase 'Recalculated' in label with 'RC'")
    # Check whether the number of months was limited
    if 'select_months' in dataset.attrs.keys():
        selected_months = str(dataset.attrs['select_months'])
        if selected_months == '[6, 7, 8, 9, 10]':
            # Replace any instances of 'Annual' and 'Yearly' with 'Summer'
            dataset_label = dataset_label.replace('Yearly Annual', 'Summer')
            dataset_label = dataset_label.replace('Yearly Yearly', 'Summer')
            dataset_label = dataset_label.replace('Annual', 'Summer')
            dataset_label = dataset_label.replace('Yearly', 'Summer')
            if verbose:
                print(f"(make_label) Replaced phrase 'Annual' or 'Yearly' in label with 'Summer'")
    
    return dataset_label
